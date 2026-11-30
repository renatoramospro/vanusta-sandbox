#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3791xg-m9n30i====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3791xg-m9n30i exit=${code}====="
exit "$code"
