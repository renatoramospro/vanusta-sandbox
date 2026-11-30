#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx32878a-v033nq====="
(
  set -e
  python 'simulate_load.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx32878a-v033nq exit=${code}====="
exit "$code"
