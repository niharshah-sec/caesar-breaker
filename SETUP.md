# Quick Setup Guide

## Windows Users

### Method 1: Add to PATH (Recommended)
1. Copy the full path to this folder (e.g., `D:\Nihar\Projects\caesar-breaker`)
2. Open System Properties → Environment Variables
3. Under "User variables", find "Path" and click Edit
4. Click New and paste the folder path
5. Click OK on all windows
6. Open new Command Prompt/PowerShell
7. Type `caesar` from anywhere!

### Method 2: Run from this folder
```cmd
cd D:\Nihar\Projects\caesar-breaker
caesar "Khoor Zruog"
```

### Method 3: Use Python directly
```cmd
python caesar_cli.py "Khoor Zruog"
```

## Unix/Linux/Mac Users

### Make script executable (one-time):
```bash
chmod +x caesar.sh
```

### Option 1: Create alias (recommended)
Add to your `~/.bashrc` or `~/.zshrc`:
```bash
alias caesar='/full/path/to/caesar-breaker/caesar.sh'
```

Then: `source ~/.bashrc` and type `caesar` from anywhere!

### Option 2: Run from this folder
```bash
./caesar.sh "Khoor Zruog"
```

### Option 3: Use Python directly
```bash
python3 caesar_cli.py "Khoor Zruog"
```

## First Run

The first time you run the tool, it will automatically download a 370k+ word dictionary (~4MB) from GitHub. This is a one-time setup and happens in the background.

You'll see:
```
Downloading word list (one-time setup)...
✓ Dictionary downloaded successfully
✓ Loaded 370,105 words from dictionary
```

## Quick Test

Try these commands to test everything works:

```bash
# Encrypt
caesar -e "Hello World" -s 3

# Decrypt
caesar -d "Khoor Zruog" -s 3

# Auto-break
caesar "Khoor Zruog"

# Interactive menu
caesar
```

## Troubleshooting

**"python is not recognized"** → Install Python 3.7+ from python.org

**"Permission denied"** (Unix) → Run `chmod +x caesar.sh`

**Dictionary download fails** → Check internet connection, or manually download from:
https://raw.githubusercontent.com/dwyl/english-words/master/words_alpha.txt
and save as `words.txt` in this folder

## Need Help?

```bash
caesar --help
```

Or just run `caesar` for interactive menu mode!
