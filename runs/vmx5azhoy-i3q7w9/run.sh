#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5azhoy-i3q7w9====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5azhoy-i3q7w9 exit=${code}====="
exit "$code"
