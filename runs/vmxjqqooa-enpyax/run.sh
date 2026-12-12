#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjqqooa-enpyax====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjqqooa-enpyax exit=${code}====="
exit "$code"
