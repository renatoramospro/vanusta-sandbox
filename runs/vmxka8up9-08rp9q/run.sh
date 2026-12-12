#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxka8up9-08rp9q====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxka8up9-08rp9q exit=${code}====="
exit "$code"
