#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxld8yuo-w4e0e5====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxld8yuo-w4e0e5 exit=${code}====="
exit "$code"
