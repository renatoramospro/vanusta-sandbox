#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjohrc3-zmfdpc====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjohrc3-zmfdpc exit=${code}====="
exit "$code"
