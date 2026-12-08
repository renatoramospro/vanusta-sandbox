#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxf0gnn7-kzp4uw====="
(
  set -e
  python 'anomaly_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxf0gnn7-kzp4uw exit=${code}====="
exit "$code"
