#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxa4wy8x-e23b2g====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxa4wy8x-e23b2g exit=${code}====="
exit "$code"
