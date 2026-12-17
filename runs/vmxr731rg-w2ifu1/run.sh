#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr731rg-w2ifu1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr731rg-w2ifu1 exit=${code}====="
exit "$code"
