#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxazo5y6-ye32i6====="
(
  set -e
  python 'main_revised.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxazo5y6-ye32i6 exit=${code}====="
exit "$code"
