#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrdxsoz-qugv11====="
(
  set -e
  python 'allocator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrdxsoz-qugv11 exit=${code}====="
exit "$code"
