#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx45nvx0-vcsx0n====="
(
  set -e
  python 'impact_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx45nvx0-vcsx0n exit=${code}====="
exit "$code"
