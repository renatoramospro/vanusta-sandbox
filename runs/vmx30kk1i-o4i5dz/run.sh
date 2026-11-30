#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx30kk1i-o4i5dz====="
(
  set -e
  python 'latency_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx30kk1i-o4i5dz exit=${code}====="
exit "$code"
