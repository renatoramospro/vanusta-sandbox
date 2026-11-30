#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3fy82r-tb34l9====="
(
  set -e
  python 'runtime_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3fy82r-tb34l9 exit=${code}====="
exit "$code"
