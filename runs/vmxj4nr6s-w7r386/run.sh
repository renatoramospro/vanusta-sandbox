#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj4nr6s-w7r386====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj4nr6s-w7r386 exit=${code}====="
exit "$code"
