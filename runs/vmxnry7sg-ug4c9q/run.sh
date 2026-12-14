#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnry7sg-ug4c9q====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnry7sg-ug4c9q exit=${code}====="
exit "$code"
