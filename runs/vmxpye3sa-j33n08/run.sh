#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpye3sa-j33n08====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpye3sa-j33n08 exit=${code}====="
exit "$code"
