#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3zm5l8-ihb55i====="
(
  set -e
  python 'slo_predictor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3zm5l8-ihb55i exit=${code}====="
exit "$code"
