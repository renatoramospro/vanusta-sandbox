#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2kdztz-ir3nxo====="
(
  set -e
  python 'race_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2kdztz-ir3nxo exit=${code}====="
exit "$code"
