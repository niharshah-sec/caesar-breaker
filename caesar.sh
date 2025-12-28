#!/bin/bash
# Caesar Cipher Tool Wrapper for Unix/Linux/Mac
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
python3 "$DIR/caesar_cli.py" "$@"
