#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb6b2c6-h6sob0====="
(
  set -e
  python 'pipeline_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb6b2c6-h6sob0 exit=${code}====="
exit "$code"
