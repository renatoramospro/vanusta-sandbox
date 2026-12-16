#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpsa7en-3fbwbz====="
(
  set -e
  python 'canary_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpsa7en-3fbwbz exit=${code}====="
exit "$code"
