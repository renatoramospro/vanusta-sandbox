#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxczosu0-czst8q====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxczosu0-czst8q exit=${code}====="
exit "$code"
