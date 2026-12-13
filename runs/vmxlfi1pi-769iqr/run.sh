#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlfi1pi-769iqr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlfi1pi-769iqr exit=${code}====="
exit "$code"
