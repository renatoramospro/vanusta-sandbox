#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9zck2f-fc0n5f====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9zck2f-fc0n5f exit=${code}====="
exit "$code"
