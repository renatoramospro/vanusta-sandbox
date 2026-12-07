#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd609nk-7va8n2====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd609nk-7va8n2 exit=${code}====="
exit "$code"
