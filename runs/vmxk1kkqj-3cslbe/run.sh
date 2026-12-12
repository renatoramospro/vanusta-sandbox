#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk1kkqj-3cslbe====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk1kkqj-3cslbe exit=${code}====="
exit "$code"
