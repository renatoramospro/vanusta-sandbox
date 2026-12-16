#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpncocq-5b98em====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpncocq-5b98em exit=${code}====="
exit "$code"
