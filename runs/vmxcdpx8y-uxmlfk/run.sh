#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcdpx8y-uxmlfk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcdpx8y-uxmlfk exit=${code}====="
exit "$code"
