#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqt5fm2-uck2f2====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqt5fm2-uck2f2 exit=${code}====="
exit "$code"
