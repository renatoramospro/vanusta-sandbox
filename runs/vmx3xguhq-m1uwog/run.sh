#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3xguhq-m1uwog====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3xguhq-m1uwog exit=${code}====="
exit "$code"
