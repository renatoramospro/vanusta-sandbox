#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx493isa-y2v0c6====="
(
  set -e
  python 'correlation_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx493isa-y2v0c6 exit=${code}====="
exit "$code"
