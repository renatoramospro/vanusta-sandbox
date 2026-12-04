#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9krxcd-4jpq4v====="
(
  set -e
  python 'backpressure_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9krxcd-4jpq4v exit=${code}====="
exit "$code"
