#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnlmj5i-o3iimb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnlmj5i-o3iimb exit=${code}====="
exit "$code"
