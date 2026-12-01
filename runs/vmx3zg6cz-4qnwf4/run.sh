#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3zg6cz-4qnwf4====="
(
  set -e
  python 'slo_predictor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3zg6cz-4qnwf4 exit=${code}====="
exit "$code"
