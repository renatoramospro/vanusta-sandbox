#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpy6ee0-4fr2d3====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpy6ee0-4fr2d3 exit=${code}====="
exit "$code"
