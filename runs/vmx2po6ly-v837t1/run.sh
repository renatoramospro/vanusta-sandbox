#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2po6ly-v837t1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2po6ly-v837t1 exit=${code}====="
exit "$code"
