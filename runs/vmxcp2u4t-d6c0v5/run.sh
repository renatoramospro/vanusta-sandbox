#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcp2u4t-d6c0v5====="
(
  set -e
  python 'risk_evaluator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcp2u4t-d6c0v5 exit=${code}====="
exit "$code"
