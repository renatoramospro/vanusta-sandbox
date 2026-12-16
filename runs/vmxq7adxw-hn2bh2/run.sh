#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq7adxw-hn2bh2====="
(
  set -e
  python 'profiler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq7adxw-hn2bh2 exit=${code}====="
exit "$code"
