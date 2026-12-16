#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpuj8ka-i94okk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpuj8ka-i94okk exit=${code}====="
exit "$code"
