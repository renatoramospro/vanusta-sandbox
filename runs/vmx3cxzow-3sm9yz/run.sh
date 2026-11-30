#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3cxzow-3sm9yz====="
(
  set -e
  python 'drift_detector_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3cxzow-3sm9yz exit=${code}====="
exit "$code"
