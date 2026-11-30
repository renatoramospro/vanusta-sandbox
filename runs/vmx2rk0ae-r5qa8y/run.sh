#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2rk0ae-r5qa8y====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2rk0ae-r5qa8y exit=${code}====="
exit "$code"
