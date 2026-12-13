#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl2z2o5-dfwoy4====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl2z2o5-dfwoy4 exit=${code}====="
exit "$code"
