#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2ipu1d-xgnvw3====="
(
  set -e
  python 'fibonacci_synthesis.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2ipu1d-xgnvw3 exit=${code}====="
exit "$code"
