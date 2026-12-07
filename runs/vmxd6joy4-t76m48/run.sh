#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd6joy4-t76m48====="
(
  set -e
  python 'simulation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd6joy4-t76m48 exit=${code}====="
exit "$code"
