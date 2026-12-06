#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbvxgty-2gufxz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbvxgty-2gufxz exit=${code}====="
exit "$code"
