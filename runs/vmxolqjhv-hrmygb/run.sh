#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxolqjhv-hrmygb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxolqjhv-hrmygb exit=${code}====="
exit "$code"
