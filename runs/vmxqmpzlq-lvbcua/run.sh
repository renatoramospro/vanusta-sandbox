#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqmpzlq-lvbcua====="
(
  set -e
  python 'scheduler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqmpzlq-lvbcua exit=${code}====="
exit "$code"
