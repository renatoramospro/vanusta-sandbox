#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx62by9x-jncfwy====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx62by9x-jncfwy exit=${code}====="
exit "$code"
