#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjfa817-uku4a4====="
(
  set -e
  python 'simulation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjfa817-uku4a4 exit=${code}====="
exit "$code"
