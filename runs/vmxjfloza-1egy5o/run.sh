#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjfloza-1egy5o====="
(
  set -e
  python 'simulation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjfloza-1egy5o exit=${code}====="
exit "$code"
