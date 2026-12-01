#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx48xydi-aqh3g0====="
(
  set -e
  python 'correlation_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx48xydi-aqh3g0 exit=${code}====="
exit "$code"
