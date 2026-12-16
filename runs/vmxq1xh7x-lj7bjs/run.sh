#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq1xh7x-lj7bjs====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq1xh7x-lj7bjs exit=${code}====="
exit "$code"
