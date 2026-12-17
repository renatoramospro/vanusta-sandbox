#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqzskae-gdc9m8====="
(
  set -e
  python 'optimizer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqzskae-gdc9m8 exit=${code}====="
exit "$code"
