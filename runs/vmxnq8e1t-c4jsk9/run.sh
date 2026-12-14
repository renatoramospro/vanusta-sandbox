#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnq8e1t-c4jsk9====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnq8e1t-c4jsk9 exit=${code}====="
exit "$code"
