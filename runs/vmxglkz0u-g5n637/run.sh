#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxglkz0u-g5n637====="
(
  set -e
  python 'monitor_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxglkz0u-g5n637 exit=${code}====="
exit "$code"
