#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxptcskm-mphnx5====="
(
  set -e
  python 'canary_fixed.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxptcskm-mphnx5 exit=${code}====="
exit "$code"
