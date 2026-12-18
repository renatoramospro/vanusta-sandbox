#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxst5xq6-xnc3az====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxst5xq6-xnc3az exit=${code}====="
exit "$code"
