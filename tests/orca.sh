#!/bin/bash
# Run in an isolated test desktop with synthetic data only.
set -eu
log=$(mktemp)
orca --version
export ACCESSIBILITY_ENABLED=1
export GTK_MODULES=gail:atk-bridge
gsettings set org.gnome.desktop.interface toolkit-accessibility true
orca --debug --debug-file="$log" &
reader=$!
cleanup() {
    kill "$reader" 2>/dev/null || true
    grep -iE 'SPEECH OUTPUT|SPEAK MESSAGE|SPEECH SERVER: Speak' "$log" | tail -150 || true
    rm -f "$log"
}
trap cleanup EXIT
sleep 4
kill -0 "$reader"
python tests/keyboard.py --orca
# Page-load timing can skip the window title. Check actual controls instead.
grep -qi "SPEECH OUTPUT: .*Or paste text" "$log"
grep -qi "SPEECH OUTPUT: .*Invalid glossary file" "$log"
