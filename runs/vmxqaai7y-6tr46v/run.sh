#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqaai7y-6tr46v====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqaai7y-6tr46v exit=${code}====="
exit "$code"
