#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj96708-2lf4iq====="
(
  set -e
  python 'simulation_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj96708-2lf4iq exit=${code}====="
exit "$code"
