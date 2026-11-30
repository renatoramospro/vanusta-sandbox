#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2ltf88-q6vunf====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2ltf88-q6vunf exit=${code}====="
exit "$code"
