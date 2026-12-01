#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx49uz7r-i0n549====="
(
  set -e
  python 'simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx49uz7r-i0n549 exit=${code}====="
exit "$code"
