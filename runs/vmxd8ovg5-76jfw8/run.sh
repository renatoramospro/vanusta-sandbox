#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd8ovg5-76jfw8====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd8ovg5-76jfw8 exit=${code}====="
exit "$code"
