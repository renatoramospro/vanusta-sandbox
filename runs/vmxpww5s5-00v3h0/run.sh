#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpww5s5-00v3h0====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpww5s5-00v3h0 exit=${code}====="
exit "$code"
