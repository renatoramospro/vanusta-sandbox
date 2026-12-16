#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqfbpgk-d8rnla====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqfbpgk-d8rnla exit=${code}====="
exit "$code"
