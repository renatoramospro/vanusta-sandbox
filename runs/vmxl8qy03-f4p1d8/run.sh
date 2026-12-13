#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl8qy03-f4p1d8====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl8qy03-f4p1d8 exit=${code}====="
exit "$code"
