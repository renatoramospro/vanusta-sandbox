#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcecz05-rqcu6r====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcecz05-rqcu6r exit=${code}====="
exit "$code"
