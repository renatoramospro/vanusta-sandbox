#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlvoe01-ji567e====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlvoe01-ji567e exit=${code}====="
exit "$code"
