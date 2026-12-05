#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxahdlha-nxl77a====="
(
  set -e
  python 'behavior_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxahdlha-nxl77a exit=${code}====="
exit "$code"
