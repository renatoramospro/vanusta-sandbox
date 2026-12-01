#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4e357s-8lue1t====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4e357s-8lue1t exit=${code}====="
exit "$code"
