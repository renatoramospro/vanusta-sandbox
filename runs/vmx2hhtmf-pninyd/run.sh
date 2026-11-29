#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2hhtmf-pninyd====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2hhtmf-pninyd exit=${code}====="
exit "$code"
