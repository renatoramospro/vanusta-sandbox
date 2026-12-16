#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqfjfnl-n4t2pc====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqfjfnl-n4t2pc exit=${code}====="
exit "$code"
