#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd3jkdq-kodlos====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd3jkdq-kodlos exit=${code}====="
exit "$code"
