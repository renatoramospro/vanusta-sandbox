#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx30zw7i-p4jytm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx30zw7i-p4jytm exit=${code}====="
exit "$code"
