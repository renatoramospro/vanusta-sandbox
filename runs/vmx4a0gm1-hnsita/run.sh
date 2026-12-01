#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4a0gm1-hnsita====="
(
  set -e
  python 'simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4a0gm1-hnsita exit=${code}====="
exit "$code"
