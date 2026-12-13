#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl83som-ndhh01====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl83som-ndhh01 exit=${code}====="
exit "$code"
