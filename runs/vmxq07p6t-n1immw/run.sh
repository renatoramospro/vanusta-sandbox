#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq07p6t-n1immw====="
(
  set -e
  python 'energy_profiler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq07p6t-n1immw exit=${code}====="
exit "$code"
