# Visual Quick Reference

## Command Cheatsheet

```bash
# Interactive Menu (easiest way)
caesar

# Encrypt
caesar -e "message" -s 3

# Decrypt with known key
caesar -d "ciphertext" -s 3

# Auto-break (find key automatically)
caesar "ciphertext"

# Show all 26 attempts
caesar "ciphertext" --show-all

# JSON output
caesar "ciphertext" --json

# File I/O
caesar -f input.txt -o output.txt

# Help
caesar --help
```

## Example Workflow

### 1. Encrypt a Secret Message
```bash
$ caesar -e "Meet me at midnight" -s 7

============================================================
Ciphertext: Tlla tl ha tpkupnoa
Shift Key: 7
============================================================
```

### 2. Send "Tlla tl ha tpkupnoa" to Your Friend

### 3. Friend Decrypts with Key
```bash
$ caesar -d "Tlla tl ha tpkupnoa" -s 7

============================================================
Plaintext: Meet me at midnight
Shift Key: 7
============================================================
```

### 4. OR Friend Auto-Breaks Without Key
```bash
$ caesar "Tlla tl ha tpkupnoa"

============================================================
Best Match (Most Likely Plaintext)
============================================================

Plaintext: Meet me at midnight
Shift Key: 7
Combined Score: 234.52
  ├─ Chi-Squared: 15.23
  ├─ Bigram: 280.00
  └─ Dictionary: 1000.00
Confidence: HIGH

============================================================
```

## Interactive Menu Example

```bash
$ caesar

============================================================
     CAESAR CIPHER TOOL
============================================================

1. Encrypt (Plain → Cipher)
2. Decrypt with known shift
3. Auto-break (Find shift automatically)
4. Exit

Choose option (1-4): 1

Enter plaintext: Hello World
Enter shift (1-25): 3

============================================================
Ciphertext: Khoor Zruog
Shift Key: 3
============================================================
```

## Confidence Levels Explained

### HIGH Confidence ✅
```
Dictionary: 1000.00 (100% valid English words)
Combined: 264.83
Chi-Squared: 33.98
Bigram: 222.22
→ This is definitely correct English text
```

### MEDIUM Confidence ⚠️
```
Dictionary: 300.00 (30% valid words)
Combined: 135.45
Chi-Squared: 8.5
Bigram: 180.00
→ Probably English, might have typos or uncommon words
```

### LOW Confidence ❌
```
Dictionary: 0.00 (no valid words)
Combined: 50.23
Chi-Squared: 3.2
Bigram: 20.00
→ Not English or very short text
```

## Common Shifts

- **Shift 3**: Classic Caesar cipher (Caesar's original)
- **Shift 13**: ROT13 (popular in forums)
- **Shift 1-25**: Any valid shift works

## Tips

✅ **DO**: Use longer texts for better accuracy  
✅ **DO**: Include common words (the, and, of, etc.)  
✅ **DO**: Use the interactive menu if you forget commands  

❌ **DON'T**: Expect HIGH confidence on very short text (< 5 words)  
❌ **DON'T**: Use numbers/symbols only (no letters = can't break)  
❌ **DON'T**: Mix multiple cipher types (this only works for Caesar)  

## One-Liners

```bash
# Encrypt and save to file
caesar -e "Secret message" -s 5 -o secret.txt

# Auto-break from file and show all attempts
caesar -f secret.txt --show-all

# Quick ROT13
caesar -e "Hello" -s 13
caesar -d "Uryyb" -s 13

# Pipeline with JSON
caesar "Khoor Zruog" --json | jq '.plaintext'
# Output: "Hello World"
```

## Troubleshooting

**LOW confidence on valid English?**
→ Text might be too short, try longer message

**Dictionary not loading?**
→ Check internet connection for first-time download
→ Or manually download words_alpha.txt from GitHub

**Can't run `caesar` command?**
→ Use `python caesar_cli.py` instead
→ Or add folder to PATH (see SETUP.md)

---

**Made by**: niharshah-sec  
**GitHub**: https://github.com/niharshah-sec/caesar-breaker  
**License**: MIT
