#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrzl293-7wxb2w====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrzl293-7wxb2w exit=${code}====="
exit "$code"
