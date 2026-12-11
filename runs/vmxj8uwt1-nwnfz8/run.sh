#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj8uwt1-nwnfz8====="
(
  set -e
  python 'simulation_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj8uwt1-nwnfz8 exit=${code}====="
exit "$code"
