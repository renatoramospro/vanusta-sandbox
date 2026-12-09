#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgm855k-n2tmcs====="
(
  set -e
  python 'monitor_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgm855k-n2tmcs exit=${code}====="
exit "$code"
