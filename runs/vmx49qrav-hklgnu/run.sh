#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx49qrav-hklgnu====="
(
  set -e
  python 'simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx49qrav-hklgnu exit=${code}====="
exit "$code"
