#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxegmx7y-mmtea7====="
(
  set -e
  python 'fl_krum_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxegmx7y-mmtea7 exit=${code}====="
exit "$code"
