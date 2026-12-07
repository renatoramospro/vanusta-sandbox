#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd8h512-tgi9lv====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd8h512-tgi9lv exit=${code}====="
exit "$code"
