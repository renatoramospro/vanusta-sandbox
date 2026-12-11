#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj6t7qg-tcjt8t====="
(
  set -e
  python 'detector_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj6t7qg-tcjt8t exit=${code}====="
exit "$code"
