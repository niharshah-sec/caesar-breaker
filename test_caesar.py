#!/usr/bin/env python3
"""
Unit tests for Caesar Cipher Breaker (Updated for v1.0 with dictionary validation)
Run: python test_caesar.py
"""

import sys
import json
import tempfile
from pathlib import Path

sys.path.insert(0, '.')

from caesar_cli import CaesarBreaker, DecryptionResult


def test_basic_decryption():
    """Test basic Caesar decryption"""
    breaker = CaesarBreaker()
    
    result = breaker._decrypt("KHOOR", 3)
    assert result == "HELLO", f"Expected 'HELLO', got '{result}'"
    print("✓ Basic decryption works")


def test_preserve_formatting():
    """Test that spaces and punctuation are preserved"""
    breaker = CaesarBreaker()
    
    result = breaker._decrypt("Khoor, Zruog!", 3)
    assert result == "Hello, World!", f"Expected 'Hello, World!', got '{result}'"
    print("✓ Formatting preservation works")


def test_case_preservation():
    """Test that upper/lower case is preserved"""
    breaker = CaesarBreaker()
    
    result = breaker._decrypt("KhOoR WoRoG", 3)
    assert result == "HeLlO TlOlD", f"Expected mixed case preservation, got '{result}'"
    print("✓ Case preservation works")


def test_chi_squared_scoring():
    """Test that English text scores higher than gibberish"""
    breaker = CaesarBreaker()
    
    english_text = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
    gibberish_text = "QEB NRFZH YOLTK CLU GRJMP LSBO QEB IXWV ALD"
    
    english_score = breaker._chi_squared_score(english_text)
    gibberish_score = breaker._chi_squared_score(gibberish_text)
    
    assert english_score > gibberish_score, \
        f"English score ({english_score}) should be > gibberish score ({gibberish_score})"
    print(f"✓ Chi-squared scoring works (English: {english_score:.2f}, Gibberish: {gibberish_score:.2f})")


def test_bigram_scoring():
    """Test that text with common bigrams scores higher"""
    breaker = CaesarBreaker()
    
    high_bigram_text = "THE THE THE THERE THEM THEN"
    low_bigram_text = "XYZ QWP JKL MNB VCX"
    
    high_score = breaker._bigram_score(high_bigram_text)
    low_score = breaker._bigram_score(low_bigram_text)
    
    assert high_score > low_score, \
        f"High bigram score ({high_score}) should be > low bigram score ({low_score})"
    print(f"✓ Bigram scoring works (High: {high_score:.2f}, Low: {low_score:.2f})")


def test_dictionary_scoring():
    """Test dictionary validation scoring"""
    breaker = CaesarBreaker()
    
    english_text = "the quick brown fox jumps over the lazy dog"
    gibberish_text = "xyz qwp jkl mnb vcx zaq wsx edc"
    
    english_score = breaker._dictionary_score(english_text)
    gibberish_score = breaker._dictionary_score(gibberish_text)
    
    assert english_score > gibberish_score, \
        f"English dict score ({english_score}) should be > gibberish ({gibberish_score})"
    
    assert english_score > 200, f"Expected reasonable dict score for English, got {english_score}"
    
    print(f"✓ Dictionary scoring works (English: {english_score:.2f}, Gibberish: {gibberish_score:.2f})")


def test_break_cipher_hello_world():
    """Test breaking 'Hello World' encrypted with key 3"""
    breaker = CaesarBreaker()
    
    ciphertext = "Khoor Zruog"
    results = breaker.break_cipher(ciphertext)
    
    best_result = results[0]
    
    assert best_result.plaintext == "Hello World", \
        f"Expected 'Hello World', got '{best_result.plaintext}'"
    assert best_result.shift == 3, \
        f"Expected shift 3, got {best_result.shift}"
    assert best_result.confidence in ["HIGH", "MEDIUM", "LOW"], \
        f"Expected valid confidence level, got {best_result.confidence}"
    
    print(f"✓ Break cipher works: '{ciphertext}' → '{best_result.plaintext}' (Key: {best_result.shift}, Confidence: {best_result.confidence})")


def test_break_cipher_rot13():
    """Test breaking ROT13 (shift 13)"""
    breaker = CaesarBreaker()
    
    ciphertext = "Uryyb Jbeyq"
    results = breaker.break_cipher(ciphertext)
    
    best_result = results[0]
    
    assert best_result.plaintext == "Hello World", \
        f"Expected 'Hello World', got '{best_result.plaintext}'"
    assert best_result.shift == 13, \
        f"Expected shift 13, got {best_result.shift}"
    
    print(f"✓ ROT13 detection works: '{ciphertext}' → '{best_result.plaintext}' (Key: {best_result.shift})")


def test_break_cipher_long_text():
    """Test with longer text for more accurate frequency analysis"""
    breaker = CaesarBreaker()
    
    plaintext = "The quick brown fox jumps over the lazy dog"
    encrypted = breaker._decrypt(plaintext, -7)
    
    results = breaker.break_cipher(encrypted)
    best_result = results[0]
    
    assert best_result.plaintext.lower() == plaintext.lower(), \
        f"Expected '{plaintext}', got '{best_result.plaintext}'"
    assert best_result.shift == 7, \
        f"Expected shift 7, got {best_result.shift}"
    
    print(f"✓ Long text breaking works (Key: {best_result.shift}, Confidence: {best_result.confidence})")


def test_confidence_levels():
    """Test that confidence levels are assigned correctly with realistic thresholds"""
    breaker = CaesarBreaker()
    
    # HIGH: dict>400 & combined>150
    high_conf = breaker._determine_confidence(
        combined=200, chi_sq=15, bigram=340, dict_score=1000
    )
    assert high_conf == "HIGH", f"Expected HIGH confidence, got {high_conf}"
    
    # MEDIUM: combined>120
    med_conf = breaker._determine_confidence(
        combined=130, chi_sq=10, bigram=200, dict_score=300
    )
    assert med_conf == "MEDIUM", f"Expected MEDIUM confidence, got {med_conf}"
    
    # LOW: doesn't meet any threshold
    low_conf = breaker._determine_confidence(
        combined=80, chi_sq=5, bigram=100, dict_score=100
    )
    assert low_conf == "LOW", f"Expected LOW confidence, got {low_conf}"
    
    print("✓ Confidence level assignment works")


def test_dictionary_boost():
    """Test that dictionary score boosts confidence"""
    breaker = CaesarBreaker()
    
    ciphertext = "Wkh txlfn eurzq ira mxpsv ryhu wkh odcb grj"
    results = breaker.break_cipher(ciphertext)
    
    best_result = results[0]
    
    assert "quick" in best_result.plaintext.lower(), \
        f"Expected to find 'quick' in plaintext"
    
    assert best_result.dictionary_score > 100, \
        f"Expected positive dict score, got {best_result.dictionary_score:.2f}"
    
    print(f"✓ Dictionary boost works (Dict score: {best_result.dictionary_score:.2f}, Confidence: {best_result.confidence})")


def test_show_all_flag():
    """Test that show_all returns all 26 results"""
    breaker = CaesarBreaker()
    
    ciphertext = "ABC"
    results = breaker.break_cipher(ciphertext, show_all=True)
    
    assert len(results) == 26, f"Expected 26 results, got {len(results)}"
    
    for i in range(len(results) - 1):
        assert results[i].combined_score >= results[i+1].combined_score, \
            "Results should be sorted by combined score"
    
    print("✓ Show all flag works (returns 26 sorted results)")


def test_edge_cases():
    """Test edge cases"""
    breaker = CaesarBreaker()
    
    result = breaker.break_cipher("")
    assert result[0].plaintext == "", "Empty string should return empty"
    assert result[0].confidence == "INVALID", "Empty string should be INVALID"
    
    # Numbers only - no letters means NO_LETTERS confidence
    result = breaker.break_cipher("12345")
    assert result[0].confidence == "NO_LETTERS", "Numbers-only should have NO_LETTERS confidence"
    
    result = breaker.break_cipher("A")
    assert len(result) > 0, "Single character should return results"
    
    result = breaker.break_cipher("!@#$%")
    assert len(result) > 0, "Special chars should return results"
    assert result[0].confidence == "NO_LETTERS", "Special chars only should have NO_LETTERS"
    
    print("✓ Edge cases handled correctly")


def test_file_operations():
    """Test file input/output functionality"""
    import subprocess
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        test_input = f.name
        f.write("Khoor Zruog")
    
    test_output = tempfile.mktemp(suffix='.txt')
    
    try:
        result = subprocess.run(
            ['python', 'caesar_cli.py', '-f', test_input, '-o', test_output],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        assert Path(test_output).exists(), "Output file should be created"
        
        content = Path(test_output).read_text()
        assert "Hello World" in content, f"Expected 'Hello World' in output, got: {content}"
        
        print("✓ File input/output works")
        
    finally:
        Path(test_input).unlink(missing_ok=True)
        Path(test_output).unlink(missing_ok=True)


def test_json_output():
    """Test JSON output format"""
    import subprocess
    
    result = subprocess.run(
        ['python', 'caesar_cli.py', 'Khoor Zruog', '--json'],
        capture_output=True,
        text=True,
        timeout=5
    )
    
    try:
        data = json.loads(result.stdout)
        
        assert 'plaintext' in data, "JSON should contain 'plaintext'"
        assert 'shift' in data, "JSON should contain 'shift'"
        assert 'confidence' in data, "JSON should contain 'confidence'"
        assert 'combined_score' in data, "JSON should contain 'combined_score'"
        assert 'dictionary_score' in data, "JSON should contain 'dictionary_score'"
        
        assert data['plaintext'] == "Hello World", f"Expected 'Hello World', got {data['plaintext']}"
        assert data['shift'] == 3, f"Expected shift 3, got {data['shift']}"
        
        print("✓ JSON output works")
        
    except json.JSONDecodeError as e:
        print(f"✗ JSON output test FAILED: Invalid JSON - {e}")
        print(f"Output was: {result.stdout}")
        raise


def test_cli_basic():
    """Test basic CLI functionality"""
    import subprocess
    
    result = subprocess.run(
        ['python', 'caesar_cli.py', 'Khoor Zruog'],
        capture_output=True,
        text=True,
        timeout=5
    )
    
    output = result.stdout
    
    assert "Hello World" in output, f"Expected 'Hello World' in output"
    assert "Shift Key: 3" in output, f"Expected 'Shift Key: 3' in output"
    
    print("✓ CLI basic usage works")


def run_all_tests():
    """Run all tests"""
    print("="*60)
    print("Running Caesar Cipher Breaker Tests (v1.0)")
    print("="*60 + "\n")
    
    tests = [
        test_basic_decryption,
        test_preserve_formatting,
        test_case_preservation,
        test_chi_squared_scoring,
        test_bigram_scoring,
        test_dictionary_scoring,
        test_break_cipher_hello_world,
        test_break_cipher_rot13,
        test_break_cipher_long_text,
        test_confidence_levels,
        test_dictionary_boost,
        test_show_all_flag,
        test_edge_cases,
        test_cli_basic,
        test_json_output,
        test_file_operations,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} FAILED: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} ERROR: {e}")
            failed += 1
    
    print("\n" + "="*60)
    print(f"Results: {passed} passed, {failed} failed")
    if failed == 0:
        print("🎉 All tests passed!")
    print("="*60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
