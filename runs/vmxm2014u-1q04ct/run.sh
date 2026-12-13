#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxm2014u-1q04ct====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxm2014u-1q04ct exit=${code}====="
exit "$code"
