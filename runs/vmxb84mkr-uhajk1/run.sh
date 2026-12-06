#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb84mkr-uhajk1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb84mkr-uhajk1 exit=${code}====="
exit "$code"
