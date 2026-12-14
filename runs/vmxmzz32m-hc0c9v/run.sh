#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxmzz32m-hc0c9v====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxmzz32m-hc0c9v exit=${code}====="
exit "$code"
