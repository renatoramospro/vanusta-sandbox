#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcx0dhe-ncv37e====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcx0dhe-ncv37e exit=${code}====="
exit "$code"
