#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxa45trn-gmrart====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxa45trn-gmrart exit=${code}====="
exit "$code"
