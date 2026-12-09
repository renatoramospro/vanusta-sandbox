#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgld9gx-iy1q5d====="
(
  set -e
  python 'monitor_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgld9gx-iy1q5d exit=${code}====="
exit "$code"
