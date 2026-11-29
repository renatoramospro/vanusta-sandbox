#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx1bwhht-hyyosm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx1bwhht-hyyosm exit=${code}====="
exit "$code"
