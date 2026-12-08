#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxepmbcb-vky3nz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxepmbcb-vky3nz exit=${code}====="
exit "$code"
