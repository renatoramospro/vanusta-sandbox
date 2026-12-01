#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx45xoq3-7frlb9====="
(
  set -e
  python 'impact_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx45xoq3-7frlb9 exit=${code}====="
exit "$code"
