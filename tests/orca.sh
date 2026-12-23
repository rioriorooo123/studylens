#!/bin/bash
# Run in an isolated test desktop with synthetic data only.
set -eu
log=$(mktemp)
orca --version
export ACCESSIBILITY_ENABLED=1
export GTK_MODULES=gail:atk-bridge
gsettings set org.gnome.desktop.interface toolkit-accessibility true
openbox &
wm=$!
orca --debug --debug-file="$log" &
reader=$!
cleanup() {
    kill "$reader" "$wm" 2>/dev/null || true
    grep -iE 'SPEECH OUTPUT|SPEAK MESSAGE|SPEECH SERVER: Speak' "$log" | tail -150 || true
    rm -f "$log"
}
trap cleanup EXIT
sleep 4
kill -0 "$reader"
python tests/keyboard.py --orca
# Require the result announcement. Report focus-dependent speech separately.
grep -qi "SPEECH OUTPUT: .*Analysis ready for pasted text" "$log"
for phrase in "Or paste text" "Invalid glossary file"; do
    if ! grep -qi "SPEECH OUTPUT: .*$phrase" "$log"; then
        echo "::warning::Orca did not report '$phrase'. Check manually."
    fi
done
