#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcubr9s-avprm2====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcubr9s-avprm2 exit=${code}====="
exit "$code"
