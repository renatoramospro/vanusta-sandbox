#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo5rsmf-kwiqy1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo5rsmf-kwiqy1 exit=${code}====="
exit "$code"
