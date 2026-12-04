#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9e8bzi-lp495b====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9e8bzi-lp495b exit=${code}====="
exit "$code"
