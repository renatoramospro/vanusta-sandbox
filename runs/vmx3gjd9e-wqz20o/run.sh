#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3gjd9e-wqz20o====="
(
  set -e
  python 'risk_prioritizer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3gjd9e-wqz20o exit=${code}====="
exit "$code"
