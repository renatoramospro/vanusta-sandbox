#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx518e9v-zd0dim====="
(
  set -e
  python 'load_test_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx518e9v-zd0dim exit=${code}====="
exit "$code"
