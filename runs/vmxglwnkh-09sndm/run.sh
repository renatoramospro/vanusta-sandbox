#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxglwnkh-09sndm====="
(
  set -e
  python 'monitor_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxglwnkh-09sndm exit=${code}====="
exit "$code"
