#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3zrr3j-0t33v8====="
(
  set -e
  python 'slo_predictor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3zrr3j-0t33v8 exit=${code}====="
exit "$code"
