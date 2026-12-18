#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxsy3c3i-d8r7to====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxsy3c3i-d8r7to exit=${code}====="
exit "$code"
