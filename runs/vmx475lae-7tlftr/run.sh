#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx475lae-7tlftr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx475lae-7tlftr exit=${code}====="
exit "$code"
