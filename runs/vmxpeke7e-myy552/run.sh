#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpeke7e-myy552====="
(
  set -e
  python 'trampoline.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpeke7e-myy552 exit=${code}====="
exit "$code"
