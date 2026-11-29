#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx16bumd-w1581w====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx16bumd-w1581w exit=${code}====="
exit "$code"
