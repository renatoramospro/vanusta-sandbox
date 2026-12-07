#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcx7wcq-hoxf76====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcx7wcq-hoxf76 exit=${code}====="
exit "$code"
