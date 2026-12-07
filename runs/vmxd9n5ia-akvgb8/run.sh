#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd9n5ia-akvgb8====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd9n5ia-akvgb8 exit=${code}====="
exit "$code"
