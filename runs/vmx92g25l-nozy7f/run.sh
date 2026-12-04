#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx92g25l-nozy7f====="
(
  set -e
  python 'cache_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx92g25l-nozy7f exit=${code}====="
exit "$code"
