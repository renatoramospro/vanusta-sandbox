#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5im4w4-1aagef====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5im4w4-1aagef exit=${code}====="
exit "$code"
