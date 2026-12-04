#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx8xac1h-2jdadj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx8xac1h-2jdadj exit=${code}====="
exit "$code"
