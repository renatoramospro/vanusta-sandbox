#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2dym4h-unwccm====="
(
  set -e
  python 'fuzz_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2dym4h-unwccm exit=${code}====="
exit "$code"
