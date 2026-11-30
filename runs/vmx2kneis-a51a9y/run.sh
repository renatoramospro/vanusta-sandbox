#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2kneis-a51a9y====="
(
  set -e
  python 'race_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2kneis-a51a9y exit=${code}====="
exit "$code"
