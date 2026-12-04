#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9ciryp-ggr06p====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9ciryp-ggr06p exit=${code}====="
exit "$code"
