#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlpgnq9-auyzfl====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlpgnq9-auyzfl exit=${code}====="
exit "$code"
