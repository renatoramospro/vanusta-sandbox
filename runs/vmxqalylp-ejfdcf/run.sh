#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqalylp-ejfdcf====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqalylp-ejfdcf exit=${code}====="
exit "$code"
