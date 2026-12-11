#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj69ycv-g2zlob====="
(
  set -e
  python 'detector_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj69ycv-g2zlob exit=${code}====="
exit "$code"
