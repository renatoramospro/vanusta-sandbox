#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx99ioen-gi59gk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx99ioen-gi59gk exit=${code}====="
exit "$code"
