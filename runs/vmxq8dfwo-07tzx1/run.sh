#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq8dfwo-07tzx1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq8dfwo-07tzx1 exit=${code}====="
exit "$code"
