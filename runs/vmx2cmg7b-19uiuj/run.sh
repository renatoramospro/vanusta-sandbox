#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2cmg7b-19uiuj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2cmg7b-19uiuj exit=${code}====="
exit "$code"
