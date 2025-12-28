# Caesar Cipher Tool 🔓

bidirectional Caesar cipher tool - encrypt plaintext, decrypt with known shift, or auto-break without knowing the key. uses frequency analysis + bigram matching + dictionary validation to find the correct shift automatically.

## features

- **encrypt** - convert plaintext → ciphertext with any shift
- **decrypt** - decode with known shift key
- **auto-break** - find the shift automatically using statistical analysis
- **interactive menu** - smooth UI, no typing .py files
- **comprehensive dictionary** - auto-downloads 370k+ English words on first run
- **bidirectional** - works both ways (plain → cipher or cipher → plain)

## the approach

combines three techniques for auto-breaking:

- **chi-squared frequency analysis (60% weight)** - checks if letter distribution matches English (E appears ~12.7%, T ~9.1%, etc.)
- **bigram pattern matching (20% weight)** - looks for common two-letter combos like TH, HE, IN that show up in real English
- **dictionary validation (20% weight)** - checks what percentage of words are actual valid English words (uses 370k+ word dictionary)

assigns confidence levels (HIGH/MEDIUM/LOW) based on realistic thresholds tuned from actual testing.

## how it works

### the math is pretty straightforward:

Caesar cipher formula:
```
encrypt: C = (P + K) mod 26
decrypt: P = (C - K) mod 26
```

challenge: given ciphertext, find K automatically

solution:
- try all 25 shifts (brute force part)
- score each result using frequency analysis
- pick the one that looks most like English

### algorithm
```
for each shift in [0-25]:
    decrypt text
    calculate chi-squared score (how close to English letter frequencies?)
    calculate bigram score (how many common patterns like TH, ER?)
    calculate dictionary score (what % of words are real English?)
    combine scores: (chi_sq × 0.6) + (bigram × 0.2) + (dict × 0.2)
    
return highest-scored result
```

**time complexity:** O(n) where n = text length (mathematically optimal - you gotta read every character at least once)

**space complexity:** O(n) for storing results

## project structure

```
caesar-breaker/
├── caesar_cli.py          # main tool (522 lines)
├── test_caesar.py         # unit tests (16 tests)
├── caesar.bat             # Windows wrapper
├── caesar.sh              # Unix/Linux/Mac wrapper
├── README.md              # this file
├── SETUP.md               # detailed setup guide
├── PROJECT_SUMMARY.md     # what we built
├── requirements.txt       # no dependencies
├── .gitignore             # standard Python ignores
├── words.txt              # 370k word dictionary (auto-downloaded)
└── .github/workflows/     # CI/CD with GitHub Actions
```

## installation

```bash
git clone https://github.com/niharshah-sec/caesar-breaker.git
cd caesar-breaker
# no dependencies - pure Python standard library

# For Windows - add to PATH to use 'caesar' command anywhere
# Or just run from this directory
```

**first run**: automatically downloads 370k+ word dictionary from GitHub (one-time setup, ~4MB)

**detailed setup**: see [SETUP.md](SETUP.md) for PATH configuration and troubleshooting

## usage

### easy way - just type `caesar`

**Windows:**
```cmd
caesar
```

**Unix/Linux/Mac:**
```bash
chmod +x caesar.sh  # first time only
./caesar.sh
```

this launches the interactive menu:
```
============================================================
     CAESAR CIPHER TOOL
============================================================

1. Encrypt (Plain → Cipher)
2. Decrypt with known shift
3. Auto-break (Find shift automatically)
4. Exit

Choose option (1-4): 
```

### encrypt plaintext
```bash
caesar -e "Hello World" -s 3
```
output:
```
============================================================
Ciphertext: Khoor Zruog
Shift Key: 3
============================================================
```

### decrypt with known shift
```bash
caesar -d "Khoor Zruog" -s 3
```
output:
```
============================================================
Plaintext: Hello World
Shift Key: 3
============================================================
```

### auto-break (find shift automatically)
```bash
caesar "Khoor Zruog"
```
output:
```
============================================================
Best Match (Most Likely Plaintext)
============================================================

Plaintext: Hello World
Shift Key: 3
Combined Score: 203.45
  ├─ Chi-Squared: 15.32
  ├─ Bigram: 340.00
  └─ Dictionary: 1000.00
Confidence: HIGH
```

### show all 26 possibilities
```bash
caesar "Khoor Zruog" --show-all
```

### file I/O
```bash
caesar -f encrypted.txt -o decrypted.txt
```

### JSON output
```bash
caesar "Khoor Zruog" --json
```

### use as Python module
```python
from caesar_cli import CaesarBreaker

breaker = CaesarBreaker()

# Encrypt
ciphertext = breaker.encrypt("Hello World", shift=3)
print(ciphertext)  # "Khoor Zruog"

# Decrypt with known shift
plaintext = breaker._decrypt("Khoor Zruog", shift=3)
print(plaintext)  # "Hello World"

# Auto-break
results = breaker.break_cipher("Khoor Zruog")
print(f"plaintext: {results[0].plaintext}")
print(f"key: {results[0].shift}")
print(f"confidence: {results[0].confidence}")
```

### all command-line options
```bash
caesar [text]                   # auto-break mode
caesar -e TEXT -s SHIFT         # encrypt
caesar -d TEXT -s SHIFT         # decrypt with known shift
caesar -f INPUT -o OUTPUT       # file I/O
caesar --show-all               # show all 26 attempts
caesar --json                   # JSON output format
caesar --interactive            # interactive menu (default if no args)
```

## testing

got proper unit tests (16 tests covering all features):
```bash
python test_caesar.py
```

```bash
python test_caesar.py
```

tests cover:
- encryption/decryption in both directions
- basic decryption accuracy
- case/formatting preservation
- scoring accuracy
- edge cases (empty, symbols, numbers)
- confidence levels
- dictionary loading and validation

## how the auto-break works

### the algorithm

Caesar cipher formula:
```
encrypt: C = (P + K) mod 26
decrypt: P = (C - K) mod 26
```

challenge: given ciphertext, find K automatically

solution:
```
for each shift in [0-25]:
    decrypt text with current shift
    calculate chi-squared score (how close to English letter frequencies?)
    calculate bigram score (how many common patterns like TH, ER?)
    calculate dictionary score (what % of words are real English?)
    combine scores: (chi_sq × 0.6) + (bigram × 0.2) + (dict × 0.2)
    
return highest-scored result with confidence level
```

**time complexity:** O(n) where n = text length  
**space complexity:** O(n) for storing results

### confidence thresholds
- **HIGH**: dict>400 & combined>150, OR combined>200 & chi_sq>10
- **MEDIUM**: combined>120, OR (chi_sq>8 & dict>200), OR (dict>300 & bigram>200)
- **LOW**: everything else

tuned based on actual testing patterns to be realistic and useful.

## examples

### example 1: encrypt your message
```bash
caesar -e "The quick brown fox jumps over the lazy dog" -s 3
# → "Wkh txlfn eurzq ira mxpsv ryhu wkh odcb grj"
```

### example 2: auto-break classic ROT13
```bash
caesar "Uryyb Jbeyq"
# → "Hello World", key: 13, confidence: HIGH
```

### example 3: decrypt with known key
```bash
caesar -d "Wkh txlfn eurzq ira mxpsv ryhu wkh odcb grj" -s 3
# → "The quick brown fox jumps over the lazy dog"
```

### example 3: with punctuation
```bash
python caesar_cli.py "Pm ol ohk h mbss kha, ol'k il abyalk!"
# → "If he had a full day, he'd be tired!", key: 7
```

## what i learned building this

- frequency analysis is surprisingly powerful for breaking simple ciphers
- chi-squared test is useful beyond just statistics class
- modular arithmetic (the mod 26 stuff) is fundamental to understanding cryptography
- writing tests first actually catches bugs early (who knew lol)
- dictionary validation is a game-changer for accuracy

## limitations

this works great for Caesar cipher specifically, but won't break:

- Vigenère (polyalphabetic substitution)
- modern encryption (AES, RSA, etc.)
- one-time pads

also needs decent text length (~20+ chars) for accurate frequency analysis. short texts can be tricky.

## future improvements

planning to add

- quadgram scoring for better accuracy
- Vigenère cipher solver
- maybe turn this into a full crypto analysis toolkit

if you have suggestions or find bugs, open an issue. always down to learn better approaches.

## why i built this

was solving some THM challenges and got tired of manually checking Caesar shifts. figured i'd automate it and learn some cryptanalysis along the way.

used Claude AI for help with the statistical methods and code structure (shoutout to AI for explaining chi-squared in a way that actually made sense). but implemented everything myself and made sure i understood every line.

if you're learning too, feel free to fork this and experiment. that's how i'm learning - building small tools and understanding how they work under the hood.

## tech details

- **language:** pure Python 3.7+ (no external deps)
- **architecture:** modular design, pre-computed frequency constants
- **testing:** unit tests covering core functionality
- **CI/CD:** GitHub Actions for automated testing (check .github/workflows/)

## contributing

if you want to improve this:

- fork it
- make changes
- run tests (python test_caesar.py)
- open a PR

always open to learning better approaches.

## acknowledgments

- my senior who roasted my first version and gave actually useful feedback
- Claude AI for helping with the math and architecture
- the crypto community for publishing frequency analysis techniques

## resources if you want to learn this stuff

- "The Code Book" by Simon Singh (great intro to cryptography)
- [Frequency Analysis on Wikipedia](https://en.wikipedia.org/wiki/Frequency_analysis)
- [MITRE ATT&CK](https://attack.mitre.org/) (for understanding real-world security)

---

built while learning. probably has room for improvement. that's the point.

if this helped you solve a CTF challenge or learn something new, that's cool. star it if you want, or don't. just here to learn and share.