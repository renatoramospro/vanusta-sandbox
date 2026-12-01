#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4vfk2z-16ly26====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4vfk2z-16ly26 exit=${code}====="
exit "$code"
