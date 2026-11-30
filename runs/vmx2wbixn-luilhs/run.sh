#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2wbixn-luilhs====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2wbixn-luilhs exit=${code}====="
exit "$code"
