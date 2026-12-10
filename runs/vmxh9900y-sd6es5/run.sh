#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxh9900y-sd6es5====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxh9900y-sd6es5 exit=${code}====="
exit "$code"
