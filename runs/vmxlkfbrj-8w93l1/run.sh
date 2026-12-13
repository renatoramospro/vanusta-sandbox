#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlkfbrj-8w93l1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlkfbrj-8w93l1 exit=${code}====="
exit "$code"
