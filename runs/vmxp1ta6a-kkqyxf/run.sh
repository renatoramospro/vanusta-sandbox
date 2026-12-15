#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp1ta6a-kkqyxf====="
(
  set -e
  python 'jit_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp1ta6a-kkqyxf exit=${code}====="
exit "$code"
