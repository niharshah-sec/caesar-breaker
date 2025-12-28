#!/usr/bin/env python3
"""
Caesar Cipher Breaker
Uses frequency analysis + bigram scoring + dictionary validation
Time Complexity: O(n) where n = text length
Space Complexity: O(n)
"""

import re
import json
import argparse
import sys
import urllib.request
from typing import Tuple, List, Set, Optional
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class DecryptionResult:
    """Stores decryption attempt with metadata"""
    plaintext: str
    shift: int
    chi_squared_score: float
    bigram_score: float
    dictionary_score: float
    combined_score: float
    confidence: str


class CaesarBreaker:
    """
    Caesar cipher breaker using statistical analysis.
    
    Scoring combines:
    - Chi-squared frequency analysis (60% weight)
    - Bigram pattern matching (20% weight)
    - Dictionary word validation (20% weight)
    """
    
    # English letter frequency (percentage)
    ENGLISH_FREQ = {
        'A': 8.2, 'B': 1.5, 'C': 2.8, 'D': 4.3, 'E': 12.7, 'F': 2.2,
        'G': 2.0, 'H': 6.1, 'I': 7.0, 'J': 0.15, 'K': 0.77, 'L': 4.0,
        'M': 2.4, 'N': 6.7, 'O': 7.5, 'P': 1.9, 'Q': 0.095, 'R': 6.0,
        'S': 6.3, 'T': 9.1, 'U': 2.8, 'V': 0.98, 'W': 2.4, 'X': 0.15,
        'Y': 2.0, 'Z': 0.074
    }
    
    # Common English bigrams
    COMMON_BIGRAMS = {
        'TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ON', 'AT', 'EN', 'ND',
        'TI', 'ES', 'OR', 'TE', 'OF', 'ED', 'IS', 'IT', 'AL', 'AR',
        'ST', 'TO', 'NT', 'NG', 'SE', 'HA', 'AS', 'OU', 'IO', 'LE'
    }
    
    # Common English words for validation
    COMMON_WORDS = {
        'THE', 'BE', 'TO', 'OF', 'AND', 'A', 'IN', 'THAT', 'HAVE', 'I',
        'IT', 'FOR', 'NOT', 'ON', 'WITH', 'HE', 'AS', 'YOU', 'DO', 'AT',
        'THIS', 'BUT', 'HIS', 'BY', 'FROM', 'THEY', 'WE', 'SAY', 'HER', 'SHE',
        'OR', 'AN', 'WILL', 'MY', 'ONE', 'ALL', 'WOULD', 'THERE', 'THEIR', 'WHAT',
        'SO', 'UP', 'OUT', 'IF', 'ABOUT', 'WHO', 'GET', 'WHICH', 'GO', 'ME',
        'WHEN', 'MAKE', 'CAN', 'LIKE', 'TIME', 'NO', 'JUST', 'HIM', 'KNOW', 'TAKE',
        'PEOPLE', 'INTO', 'YEAR', 'YOUR', 'GOOD', 'SOME', 'COULD', 'THEM', 'SEE', 'OTHER',
        'THAN', 'THEN', 'NOW', 'LOOK', 'ONLY', 'COME', 'ITS', 'OVER', 'THINK', 'ALSO',
        'BACK', 'AFTER', 'USE', 'TWO', 'HOW', 'OUR', 'WORK', 'FIRST', 'WELL', 'WAY',
        'EVEN', 'NEW', 'WANT', 'BECAUSE', 'ANY', 'THESE', 'GIVE', 'DAY', 'MOST', 'US',
        'IS', 'WAS', 'ARE', 'BEEN', 'HAS', 'HAD', 'WERE', 'SAID', 'DID', 'HAVING',
        'MAY', 'SHOULD', 'AM', 'BEING', 'ABLE', 'DOES', 'DUE', 'DURING', 'EACH', 'EARLY'
    }
    
    def __init__(self, quiet: bool = False):
        """Initialize with pre-computed data and load dictionary"""
        self.total_freq = sum(self.ENGLISH_FREQ.values())
        self.quiet = quiet
        self.dictionary = self._load_dictionary()
    
    def _load_dictionary(self) -> Set[str]:
        """Load dictionary from file or download if missing"""
        dict_file = Path(__file__).parent / 'words.txt'
        
        # If dictionary doesn't exist, download it
        if not dict_file.exists():
            if not self.quiet:
                print("Downloading word list (one-time setup)...", file=sys.stderr)
            try:
                url = 'https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt'
                urllib.request.urlretrieve(url, dict_file)
                if not self.quiet:
                    print("✓ Dictionary downloaded successfully", file=sys.stderr)
            except Exception as e:
                if not self.quiet:
                    print(f"Warning: Could not download dictionary: {e}", file=sys.stderr)
                    print("Using built-in word list instead.", file=sys.stderr)
                return self.COMMON_WORDS
        
        # Load dictionary from file
        try:
            with open(dict_file, 'r', encoding='utf-8') as f:
                words = {line.strip().upper() for line in f if line.strip()}
            if not self.quiet:
                print(f"✓ Loaded {len(words):,} words from dictionary", file=sys.stderr)
            return words
        except Exception as e:
            if not self.quiet:
                print(f"Warning: Could not load dictionary: {e}", file=sys.stderr)
            return self.COMMON_WORDS
    
    def encrypt(self, plaintext: str, shift: int) -> str:
        """Encrypt plaintext using Caesar shift"""
        return self._decrypt(plaintext, -shift)  # Encrypt is just decrypt with negative shift
    
    def break_cipher(self, ciphertext: str, show_all: bool = False) -> List[DecryptionResult]:
        """
        Break Caesar cipher by trying all shifts.
        
        Args:
            ciphertext: The encrypted text
            show_all: If True, returns all 26 attempts; if False, returns best match
            
        Returns:
            List of DecryptionResult objects, sorted by combined score
        """
        if not ciphertext or not isinstance(ciphertext, str):
            return [DecryptionResult("", 0, 0, 0, 0, 0, "INVALID")]
        
        clean_text = re.sub(r'[^A-Za-z]', '', ciphertext.upper())
        
        if not clean_text:
            return [DecryptionResult("", 0, 0, 0, 0, 0, "NO_LETTERS")]
        
        results = []
        for shift in range(26):
            decrypted = self._decrypt(ciphertext, shift)
            clean_decrypted = re.sub(r'[^A-Za-z]', '', decrypted.upper())
            
            # Calculate all scores
            chi_sq = self._chi_squared_score(clean_decrypted)
            bigram = self._bigram_score(clean_decrypted)
            dict_score = self._dictionary_score(decrypted)
            
            # Combined score with weights
            combined = (chi_sq * 0.6) + (bigram * 0.2) + (dict_score * 0.2)
            
            confidence = self._determine_confidence(combined, chi_sq, bigram, dict_score)
            
            results.append(DecryptionResult(
                plaintext=decrypted,
                shift=shift,
                chi_squared_score=chi_sq,
                bigram_score=bigram,
                dictionary_score=dict_score,
                combined_score=combined,
                confidence=confidence
            ))
        
        results.sort(key=lambda x: x.combined_score, reverse=True)
        return results if show_all else [results[0]]
    
    def _decrypt(self, ciphertext: str, shift: int) -> str:
        """Decrypt using Caesar shift (preserves non-alphabetic chars)"""
        result = []
        for char in ciphertext:
            if char.isalpha():
                base = ord('A') if char.isupper() else ord('a')
                shifted = (ord(char) - base - shift) % 26
                result.append(chr(base + shifted))
            else:
                result.append(char)
        return ''.join(result)
    
    def _chi_squared_score(self, text: str) -> float:
        """Chi-squared test for frequency match (higher = better)"""
        if not text:
            return 0
        
        letter_counts = {chr(i): 0 for i in range(ord('A'), ord('Z') + 1)}
        total_letters = 0
        
        for char in text:
            if char.isalpha():
                letter_counts[char.upper()] += 1
                total_letters += 1
        
        if total_letters == 0:
            return 0
        
        chi_squared = 0
        for letter, expected_freq in self.ENGLISH_FREQ.items():
            observed_count = letter_counts[letter]
            expected_count = (expected_freq / 100) * total_letters
            
            if expected_count > 0:
                chi_squared += ((observed_count - expected_count) ** 2) / expected_count
        
        # Invert chi-squared: lower value is better, so convert to high score for good matches
        return 1000 / (1 + chi_squared)
    
    def _bigram_score(self, text: str) -> float:
        """Score based on common bigram patterns (higher = better)"""
        if len(text) < 2:
            return 0
        
        bigrams = [text[i:i+2] for i in range(len(text) - 1)]
        common_count = sum(1 for bg in bigrams if bg in self.COMMON_BIGRAMS)
        
        if len(bigrams) == 0:
            return 0
        
        percentage = (common_count / len(bigrams)) * 100
        return percentage * 10
    
    def _dictionary_score(self, text: str) -> float:
        """
        Check how many words are valid English words.
        Returns score 0-1000 based on percentage of valid words.
        """
        words = re.findall(r'[A-Za-z]+', text.upper())
        
        if not words:
            return 0
        
        valid_count = sum(1 for word in words if word in self.dictionary)
        percentage = (valid_count / len(words)) * 100
        
        return percentage * 10
    
    def _determine_confidence(self, combined: float, chi_sq: float, 
                            bigram: float, dict_score: float) -> str:
        """Determine confidence level with realistic thresholds"""
        # HIGH confidence: Strong indicators across multiple metrics
        if dict_score > 400 and combined > 150:
            return "HIGH"
        if combined > 200 and chi_sq > 10:
            return "HIGH"
        
        # MEDIUM confidence: Decent scores in key metrics
        if combined > 120 or (chi_sq > 8 and dict_score > 200):
            return "MEDIUM"
        if dict_score > 300 and bigram > 200:
            return "MEDIUM"
        
        # LOW confidence: Everything else
        return "LOW"


def print_result(result: DecryptionResult, rank: Optional[int] = None, json_output: bool = False):
    """Print a decryption result or output JSON"""
    
    if json_output:
        print(json.dumps(asdict(result), indent=2))
        return
    
    rank_str = f"#{rank} " if rank else ""
    
    colors = {
        'HIGH': '\033[92m',
        'MEDIUM': '\033[93m',
        'LOW': '\033[91m',
        'RESET': '\033[0m'
    }
    
    confidence_color = colors.get(result.confidence, colors['RESET'])
    
    print(f"\n{rank_str}{'='*60}")
    print(f"Plaintext: {result.plaintext}")
    print(f"Shift Key: {result.shift}")
    print(f"Combined Score: {result.combined_score:.2f}")
    print(f"  ├─ Chi-Squared: {result.chi_squared_score:.2f}")
    print(f"  ├─ Bigram: {result.bigram_score:.2f}")
    print(f"  └─ Dictionary: {result.dictionary_score:.2f}")
    print(f"Confidence: {confidence_color}{result.confidence}{colors['RESET']}")


def interactive_mode():
    """Interactive menu for easy usage"""
    print("\n" + "="*60)
    print("     CAESAR CIPHER TOOL")
    print("="*60)
    print("\n1. Encrypt (Plain → Cipher)")
    print("2. Decrypt with known shift")
    print("3. Auto-break (Find shift automatically)")
    print("4. Exit")
    
    choice = input("\nChoose option (1-4): ").strip()
    
    breaker = CaesarBreaker()
    
    if choice == '1':
        # Encrypt mode
        plaintext = input("\nEnter plaintext: ").strip()
        if not plaintext:
            print("Error: No text provided")
            return
        
        try:
            shift = int(input("Enter shift (1-25): ").strip())
            if not 1 <= shift <= 25:
                print("Error: Shift must be between 1 and 25")
                return
        except ValueError:
            print("Error: Invalid shift value")
            return
        
        ciphertext = breaker.encrypt(plaintext, shift)
        print("\n" + "="*60)
        print(f"Ciphertext: {ciphertext}")
        print(f"Shift Key: {shift}")
        print("="*60 + "\n")
    
    elif choice == '2':
        # Decrypt with known shift
        ciphertext = input("\nEnter ciphertext: ").strip()
        if not ciphertext:
            print("Error: No text provided")
            return
        
        try:
            shift = int(input("Enter shift key (1-25): ").strip())
            if not 1 <= shift <= 25:
                print("Error: Shift must be between 1 and 25")
                return
        except ValueError:
            print("Error: Invalid shift value")
            return
        
        plaintext = breaker._decrypt(ciphertext, shift)
        print("\n" + "="*60)
        print(f"Plaintext: {plaintext}")
        print(f"Shift Key: {shift}")
        print("="*60 + "\n")
    
    elif choice == '3':
        # Auto-break mode
        ciphertext = input("\nEnter ciphertext: ").strip()
        if not ciphertext:
            print("Error: No text provided")
            return
        
        show_all = input("Show all 26 attempts? (y/n): ").strip().lower() == 'y'
        
        results = breaker.break_cipher(ciphertext, show_all=show_all)
        
        print("\n" + "="*60)
        if show_all:
            print("All 26 Possible Decryptions (Ranked by Confidence)")
        else:
            print("Best Match (Most Likely Plaintext)")
        print("="*60)
        
        if show_all:
            for i, result in enumerate(results, 1):
                print_result(result, rank=i)
        else:
            print_result(results[0])
        
        print("\n" + "="*60 + "\n")
    
    elif choice == '4':
        print("\nGoodbye!\n")
        sys.exit(0)
    
    else:
        print("\nInvalid option. Please choose 1-4.\n")


def main():
    """CLI interface with improved UX"""
    
    parser = argparse.ArgumentParser(
        description='Caesar Cipher Tool - Encrypt, Decrypt, or Auto-Break',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  caesar "Khoor Zruog"                    # Auto-break
  caesar -e "Hello World" -s 3            # Encrypt with shift 3
  caesar -d "Khoor Zruog" -s 3            # Decrypt with shift 3
  caesar -f input.txt -o output.txt       # File I/O
  caesar --interactive                    # Interactive menu
        '''
    )
    
    parser.add_argument('text', nargs='?', help='The text to process')
    parser.add_argument('-e', '--encrypt', action='store_true',
                       help='Encrypt mode (requires -s shift)')
    parser.add_argument('-d', '--decrypt', action='store_true',
                       help='Decrypt mode with known shift (requires -s)')
    parser.add_argument('-s', '--shift', type=int, help='Shift key (1-25)')
    parser.add_argument('-f', '--file', type=str, help='Read text from file')
    parser.add_argument('-o', '--output', type=str, help='Write result to file')
    parser.add_argument('-a', '--show-all', action='store_true', 
                       help='Show all 26 possible decryptions (auto-break mode)')
    parser.add_argument('-j', '--json', action='store_true',
                       help='Output in JSON format')
    parser.add_argument('-i', '--interactive', action='store_true',
                       help='Interactive menu mode')
    
    args = parser.parse_args()
    
    # Interactive mode
    if args.interactive or (not args.text and not args.file):
        interactive_mode()
        return
    
    # Get text from file or argument
    text = None
    
    if args.file:
        try:
            text = Path(args.file).read_text(encoding='utf-8').strip()
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found", file=sys.stderr)
            sys.exit(1)
        except IOError as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.text:
        text = args.text
    else:
        print("Error: No text provided", file=sys.stderr)
        print("Use --interactive for menu mode or provide text argument", file=sys.stderr)
        sys.exit(1)
    
    if not text:
        print("Error: Empty text provided", file=sys.stderr)
        sys.exit(1)
    
    # Initialize breaker (quiet mode for JSON output)
    breaker = CaesarBreaker(quiet=args.json)
    
    # Encrypt mode
    if args.encrypt:
        if args.shift is None:
            print("Error: --shift required for encryption", file=sys.stderr)
            sys.exit(1)
        if not 1 <= args.shift <= 25:
            print("Error: Shift must be between 1 and 25", file=sys.stderr)
            sys.exit(1)
        
        result_text = breaker.encrypt(text, args.shift)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(result_text)
            print(f"✓ Encrypted text written to {args.output}")
        else:
            print("\n" + "="*60)
            print(f"Ciphertext: {result_text}")
            print(f"Shift Key: {args.shift}")
            print("="*60 + "\n")
        return
    
    # Decrypt mode with known shift
    if args.decrypt:
        if args.shift is None:
            print("Error: --shift required for decryption", file=sys.stderr)
            sys.exit(1)
        if not 1 <= args.shift <= 25:
            print("Error: Shift must be between 1 and 25", file=sys.stderr)
            sys.exit(1)
        
        result_text = breaker._decrypt(text, args.shift)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(result_text)
            print(f"✓ Decrypted text written to {args.output}")
        else:
            print("\n" + "="*60)
            print(f"Plaintext: {result_text}")
            print(f"Shift Key: {args.shift}")
            print("="*60 + "\n")
        return
    
    # Auto-break mode (default)
    try:
        results = breaker.break_cipher(text, show_all=args.show_all)
        
        if not results or results[0].confidence == "INVALID":
            print("Error: No valid text found in input", file=sys.stderr)
            sys.exit(1)
    except Exception as e:
        print(f"Error during decryption: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Handle output
    if args.output:
        try:
            with open(args.output, 'w') as f:
                if args.json:
                    json.dump([asdict(r) for r in results], f, indent=2)
                else:
                    f.write(f"Plaintext: {results[0].plaintext}\n")
                    f.write(f"Shift Key: {results[0].shift}\n")
                    f.write(f"Confidence: {results[0].confidence}\n")
            print(f"✓ Results written to {args.output}")
        except IOError as e:
            print(f"Error writing to file: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # Print to console
        if not args.json:
            print("\n" + "="*60)
            if args.show_all:
                print("All 26 Possible Decryptions (Ranked by Confidence)")
            else:
                print("Best Match")
            print("="*60)
        
        if args.show_all:
            for i, result in enumerate(results, 1):
                print_result(result, rank=i, json_output=args.json)
        else:
            print_result(results[0], json_output=args.json)
        
        if not args.json:
            print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()