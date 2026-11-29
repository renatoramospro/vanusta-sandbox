#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2f8z6g-wo91v7====="
(
  set -e
  python 'cache_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2f8z6g-wo91v7 exit=${code}====="
exit "$code"
