#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx29b3om-5jsh9a====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx29b3om-5jsh9a exit=${code}====="
exit "$code"
