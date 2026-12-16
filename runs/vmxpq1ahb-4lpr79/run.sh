#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpq1ahb-4lpr79====="
(
  set -e
  python 'ssa_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpq1ahb-4lpr79 exit=${code}====="
exit "$code"
