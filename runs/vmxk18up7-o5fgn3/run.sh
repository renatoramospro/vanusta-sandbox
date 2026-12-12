#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk18up7-o5fgn3====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk18up7-o5fgn3 exit=${code}====="
exit "$code"
