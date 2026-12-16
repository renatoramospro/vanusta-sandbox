#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpobger-42etam====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpobger-42etam exit=${code}====="
exit "$code"
