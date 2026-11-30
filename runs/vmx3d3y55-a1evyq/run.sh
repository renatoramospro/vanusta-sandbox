#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3d3y55-a1evyq====="
(
  set -e
  python 'drift_detector_reconcile.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3d3y55-a1evyq exit=${code}====="
exit "$code"
