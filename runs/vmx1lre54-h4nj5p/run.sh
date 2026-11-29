#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx1lre54-h4nj5p====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx1lre54-h4nj5p exit=${code}====="
exit "$code"
