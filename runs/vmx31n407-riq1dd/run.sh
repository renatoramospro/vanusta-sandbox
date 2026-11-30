#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx31n407-riq1dd====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx31n407-riq1dd exit=${code}====="
exit "$code"
