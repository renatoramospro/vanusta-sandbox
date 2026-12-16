#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpfyklv-8md6sw====="
(
  set -e
  python 'ssa_destruction.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpfyklv-8md6sw exit=${code}====="
exit "$code"
