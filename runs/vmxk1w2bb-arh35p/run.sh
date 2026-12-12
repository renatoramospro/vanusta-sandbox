#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk1w2bb-arh35p====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk1w2bb-arh35p exit=${code}====="
exit "$code"
