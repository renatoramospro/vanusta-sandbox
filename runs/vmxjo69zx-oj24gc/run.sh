#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjo69zx-oj24gc====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjo69zx-oj24gc exit=${code}====="
exit "$code"
