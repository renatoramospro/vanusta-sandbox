#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx0mud1y-nef0os====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx0mud1y-nef0os exit=${code}====="
exit "$code"
