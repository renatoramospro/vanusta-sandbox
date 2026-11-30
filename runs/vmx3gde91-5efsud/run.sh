#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3gde91-5efsud====="
(
  set -e
  python 'risk_prioritizer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3gde91-5efsud exit=${code}====="
exit "$code"
