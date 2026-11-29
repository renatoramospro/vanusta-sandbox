#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2gbnnz-ni8rtu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2gbnnz-ni8rtu exit=${code}====="
exit "$code"
