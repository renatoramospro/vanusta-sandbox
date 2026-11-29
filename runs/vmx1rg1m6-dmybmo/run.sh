#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx1rg1m6-dmybmo====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx1rg1m6-dmybmo exit=${code}====="
exit "$code"
