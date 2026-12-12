#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk8mu4q-suuw05====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk8mu4q-suuw05 exit=${code}====="
exit "$code"
