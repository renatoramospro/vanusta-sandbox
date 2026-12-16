#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqhsien-nyjwu7====="
(
  set -e
  python 'pgo_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqhsien-nyjwu7 exit=${code}====="
exit "$code"
