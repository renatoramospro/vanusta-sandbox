#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp49xm9-k4frhf====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp49xm9-k4frhf exit=${code}====="
exit "$code"
