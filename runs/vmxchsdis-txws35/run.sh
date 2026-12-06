#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxchsdis-txws35====="
(
  set -e
  python 'pqc_comparison.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxchsdis-txws35 exit=${code}====="
exit "$code"
