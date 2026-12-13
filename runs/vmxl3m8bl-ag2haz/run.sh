#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl3m8bl-ag2haz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl3m8bl-ag2haz exit=${code}====="
exit "$code"
