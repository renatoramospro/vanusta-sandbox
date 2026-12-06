#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxby6d49-0dwem8====="
(
  set -e
  python 'simulate_access.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxby6d49-0dwem8 exit=${code}====="
exit "$code"
