#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxegfbds-3adfux====="
(
  set -e
  python 'fl_krum_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxegfbds-3adfux exit=${code}====="
exit "$code"
