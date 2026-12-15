#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxobo3h6-codm0w====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxobo3h6-codm0w exit=${code}====="
exit "$code"
