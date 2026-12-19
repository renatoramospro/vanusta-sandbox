#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxu8xarh-wjwqf7====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxu8xarh-wjwqf7 exit=${code}====="
exit "$code"
