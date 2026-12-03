#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx76r4gf-9z4705====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx76r4gf-9z4705 exit=${code}====="
exit "$code"
