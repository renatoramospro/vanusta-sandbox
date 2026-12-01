#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4kjk41-633jzz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4kjk41-633jzz exit=${code}====="
exit "$code"
