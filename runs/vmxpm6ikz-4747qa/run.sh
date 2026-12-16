#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpm6ikz-4747qa====="
(
  set -e
  python 'deopt_advanced.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpm6ikz-4747qa exit=${code}====="
exit "$code"
