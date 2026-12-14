#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnb861g-e63m5a====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnb861g-e63m5a exit=${code}====="
exit "$code"
