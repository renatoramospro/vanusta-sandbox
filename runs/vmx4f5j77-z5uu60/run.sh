#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4f5j77-z5uu60====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4f5j77-z5uu60 exit=${code}====="
exit "$code"
