#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxczgzu9-pz43hu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxczgzu9-pz43hu exit=${code}====="
exit "$code"
