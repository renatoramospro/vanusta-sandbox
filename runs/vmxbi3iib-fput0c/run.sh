#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbi3iib-fput0c====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbi3iib-fput0c exit=${code}====="
exit "$code"
