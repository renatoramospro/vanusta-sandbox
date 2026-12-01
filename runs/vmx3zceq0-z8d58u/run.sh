#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3zceq0-z8d58u====="
(
  set -e
  python 'slo_predictor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3zceq0-z8d58u exit=${code}====="
exit "$code"
