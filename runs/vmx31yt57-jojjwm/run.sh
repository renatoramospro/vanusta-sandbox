#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx31yt57-jojjwm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx31yt57-jojjwm exit=${code}====="
exit "$code"
