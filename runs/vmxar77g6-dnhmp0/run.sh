#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxar77g6-dnhmp0====="
(
  set -e
  python 'integrity_check.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxar77g6-dnhmp0 exit=${code}====="
exit "$code"
