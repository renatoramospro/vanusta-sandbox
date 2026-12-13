#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxldkkr8-zr6u31====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxldkkr8-zr6u31 exit=${code}====="
exit "$code"
