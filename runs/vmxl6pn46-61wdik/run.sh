#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl6pn46-61wdik====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl6pn46-61wdik exit=${code}====="
exit "$code"
