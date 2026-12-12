#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk11ci8-2gkae5====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk11ci8-2gkae5 exit=${code}====="
exit "$code"
