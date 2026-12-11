#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjf2m01-ov0hx1====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjf2m01-ov0hx1 exit=${code}====="
exit "$code"
