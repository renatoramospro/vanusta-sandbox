#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb7wyfy-uexgxj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb7wyfy-uexgxj exit=${code}====="
exit "$code"
