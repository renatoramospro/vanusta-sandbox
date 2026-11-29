#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2evjoa-68czl5====="
(
  set -e
  python 'wal_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2evjoa-68czl5 exit=${code}====="
exit "$code"
