#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl1krov-8ugkcg====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl1krov-8ugkcg exit=${code}====="
exit "$code"
