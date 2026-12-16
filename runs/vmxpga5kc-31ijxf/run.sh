#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpga5kc-31ijxf====="
(
  set -e
  python 'ssa_destruction_v2.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpga5kc-31ijxf exit=${code}====="
exit "$code"
