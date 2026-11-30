#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3d9l4j-dh6q1j====="
(
  set -e
  python 'drift_detector_reconcile.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3d9l4j-dh6q1j exit=${code}====="
exit "$code"
