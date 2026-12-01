#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4bthvz-tyec96====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4bthvz-tyec96 exit=${code}====="
exit "$code"
