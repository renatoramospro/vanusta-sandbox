#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4gbxtq-dlq7ew====="
(
  set -e
  python 'benchmark_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4gbxtq-dlq7ew exit=${code}====="
exit "$code"
