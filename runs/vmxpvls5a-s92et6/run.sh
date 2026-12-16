#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpvls5a-s92et6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpvls5a-s92et6 exit=${code}====="
exit "$code"
