#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbb0srn-il5jrc====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbb0srn-il5jrc exit=${code}====="
exit "$code"
