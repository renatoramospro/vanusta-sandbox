#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5bqddp-uvrn5w====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5bqddp-uvrn5w exit=${code}====="
exit "$code"
