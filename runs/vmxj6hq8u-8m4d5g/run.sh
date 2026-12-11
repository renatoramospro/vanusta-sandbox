#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj6hq8u-8m4d5g====="
(
  set -e
  python 'detector_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj6hq8u-8m4d5g exit=${code}====="
exit "$code"
