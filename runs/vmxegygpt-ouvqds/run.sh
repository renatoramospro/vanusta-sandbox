#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxegygpt-ouvqds====="
(
  set -e
  python 'fl_krum_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxegygpt-ouvqds exit=${code}====="
exit "$code"
