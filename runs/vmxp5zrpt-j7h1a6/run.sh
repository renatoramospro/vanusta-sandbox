#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp5zrpt-j7h1a6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp5zrpt-j7h1a6 exit=${code}====="
exit "$code"
