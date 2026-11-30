#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3g9kaq-p49wk2====="
(
  set -e
  python 'risk_prioritizer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3g9kaq-p49wk2 exit=${code}====="
exit "$code"
