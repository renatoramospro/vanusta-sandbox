#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4gztor-kb0tyb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4gztor-kb0tyb exit=${code}====="
exit "$code"
