#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5mng6t-0qgnnd====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5mng6t-0qgnnd exit=${code}====="
exit "$code"
