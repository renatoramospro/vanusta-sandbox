#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxf13ml5-kjwiqw====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxf13ml5-kjwiqw exit=${code}====="
exit "$code"
