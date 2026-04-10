#!/usr/bin/env bash
# Use first Python that can import tkinter (Homebrew python3 often lacks it).
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
MAIN="$DIR/main.py"

try() {
  [ -x "$1" ] || return 1
  "$1" -c "import tkinter" 2>/dev/null || return 1
  exec "$1" "$MAIN"
}

try /opt/homebrew/opt/python-tk@3.13/bin/python3.13
try /opt/homebrew/opt/python-tk@3.12/bin/python3.12
try /usr/local/opt/python-tk@3.13/bin/python3.13
try /usr/local/opt/python-tk@3.12/bin/python3.12
try /Library/Frameworks/Python.framework/Versions/3.13/bin/python3
try /Library/Frameworks/Python.framework/Versions/3.12/bin/python3

echo "No Python with Tkinter found."
echo ""
echo "Fix (pick one):"
echo "  1) Homebrew:  brew install python-tk@3.13"
echo "     Then run:  /opt/homebrew/opt/python-tk@3.13/bin/python3.13 $MAIN"
echo "  2) If brew fails with permission errors, fix ownership then retry:"
echo "     sudo chown -R \"\$(whoami)\" /opt/homebrew"
echo "  3) Install from https://www.python.org/downloads/ (includes Tk)"
exit 1
