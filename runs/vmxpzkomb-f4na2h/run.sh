#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpzkomb-f4na2h====="
(
  set -e
  python 'profiler_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpzkomb-f4na2h exit=${code}====="
exit "$code"
