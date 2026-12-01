#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4g5c9l-n3meob====="
(
  set -e
  python 'benchmark_optimized.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4g5c9l-n3meob exit=${code}====="
exit "$code"
