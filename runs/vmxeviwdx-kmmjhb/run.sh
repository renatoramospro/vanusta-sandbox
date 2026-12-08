#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeviwdx-kmmjhb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeviwdx-kmmjhb exit=${code}====="
exit "$code"
