#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxagx2nz-oscwfz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxagx2nz-oscwfz exit=${code}====="
exit "$code"
