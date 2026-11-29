#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2cqb0o-2vz1i6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2cqb0o-2vz1i6 exit=${code}====="
exit "$code"
