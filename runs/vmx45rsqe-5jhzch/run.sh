#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx45rsqe-5jhzch====="
(
  set -e
  python 'impact_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx45rsqe-5jhzch exit=${code}====="
exit "$code"
