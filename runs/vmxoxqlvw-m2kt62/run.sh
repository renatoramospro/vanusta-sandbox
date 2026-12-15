#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxoxqlvw-m2kt62====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxoxqlvw-m2kt62 exit=${code}====="
exit "$code"
