#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcqompw-ftpzt0====="
(
  set -e
  python 'timing_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcqompw-ftpzt0 exit=${code}====="
exit "$code"
