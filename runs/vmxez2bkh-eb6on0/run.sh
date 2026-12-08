#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxez2bkh-eb6on0====="
(
  set -e
  python 'detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxez2bkh-eb6on0 exit=${code}====="
exit "$code"
