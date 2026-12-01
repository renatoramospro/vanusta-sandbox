#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx41z3lu-phwqon====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx41z3lu-phwqon exit=${code}====="
exit "$code"
