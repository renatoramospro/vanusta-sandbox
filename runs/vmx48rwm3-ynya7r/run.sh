#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx48rwm3-ynya7r====="
(
  set -e
  python 'correlation_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx48rwm3-ynya7r exit=${code}====="
exit "$code"
