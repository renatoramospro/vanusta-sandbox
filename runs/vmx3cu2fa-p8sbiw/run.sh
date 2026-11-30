#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3cu2fa-p8sbiw====="
(
  set -e
  python 'drift_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3cu2fa-p8sbiw exit=${code}====="
exit "$code"
