#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl20b7h-rnphzi====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl20b7h-rnphzi exit=${code}====="
exit "$code"
