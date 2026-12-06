#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbl3i09-1rejy8====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbl3i09-1rejy8 exit=${code}====="
exit "$code"
