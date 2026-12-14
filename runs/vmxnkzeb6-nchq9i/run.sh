#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnkzeb6-nchq9i====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnkzeb6-nchq9i exit=${code}====="
exit "$code"
