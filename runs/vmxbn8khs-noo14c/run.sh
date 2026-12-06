#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbn8khs-noo14c====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbn8khs-noo14c exit=${code}====="
exit "$code"
