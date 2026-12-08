#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxf08wy2-s44mp1====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxf08wy2-s44mp1 exit=${code}====="
exit "$code"
