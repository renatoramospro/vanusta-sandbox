#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbjx3uc-ffaca7====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbjx3uc-ffaca7 exit=${code}====="
exit "$code"
