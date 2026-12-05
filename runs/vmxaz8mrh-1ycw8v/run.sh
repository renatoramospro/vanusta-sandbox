#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaz8mrh-1ycw8v====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaz8mrh-1ycw8v exit=${code}====="
exit "$code"
