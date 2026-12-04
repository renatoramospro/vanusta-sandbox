#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx949v36-9zcnw7====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx949v36-9zcnw7 exit=${code}====="
exit "$code"
