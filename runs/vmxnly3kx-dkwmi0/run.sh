#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnly3kx-dkwmi0====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnly3kx-dkwmi0 exit=${code}====="
exit "$code"
