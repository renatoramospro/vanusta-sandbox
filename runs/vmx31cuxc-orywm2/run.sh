#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx31cuxc-orywm2====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx31cuxc-orywm2 exit=${code}====="
exit "$code"
