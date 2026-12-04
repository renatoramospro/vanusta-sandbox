#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9lb3pa-0rmxls====="
(
  set -e
  python 'backpressure_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9lb3pa-0rmxls exit=${code}====="
exit "$code"
