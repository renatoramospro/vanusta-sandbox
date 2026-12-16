#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq93x2h-wmyf54====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq93x2h-wmyf54 exit=${code}====="
exit "$code"
