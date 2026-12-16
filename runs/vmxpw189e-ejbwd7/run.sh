#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpw189e-ejbwd7====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpw189e-ejbwd7 exit=${code}====="
exit "$code"
