#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnt4kjr-2hkfa2====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnt4kjr-2hkfa2 exit=${code}====="
exit "$code"
