#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxf0s5ut-9karzd====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxf0s5ut-9karzd exit=${code}====="
exit "$code"
