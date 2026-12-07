#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd7epce-cj2p5p====="
(
  set -e
  python 'simulation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd7epce-cj2p5p exit=${code}====="
exit "$code"
