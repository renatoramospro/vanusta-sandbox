#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqtd58u-2r6dk5====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqtd58u-2r6dk5 exit=${code}====="
exit "$code"
