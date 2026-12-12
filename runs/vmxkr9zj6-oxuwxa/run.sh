#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkr9zj6-oxuwxa====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkr9zj6-oxuwxa exit=${code}====="
exit "$code"
