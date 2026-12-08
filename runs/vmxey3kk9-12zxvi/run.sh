#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxey3kk9-12zxvi====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxey3kk9-12zxvi exit=${code}====="
exit "$code"
