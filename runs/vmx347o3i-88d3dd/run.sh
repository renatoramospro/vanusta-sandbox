#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx347o3i-88d3dd====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx347o3i-88d3dd exit=${code}====="
exit "$code"
