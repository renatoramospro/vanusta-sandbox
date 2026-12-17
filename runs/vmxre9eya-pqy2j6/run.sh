#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxre9eya-pqy2j6====="
(
  set -e
  python 'allocator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxre9eya-pqy2j6 exit=${code}====="
exit "$code"
