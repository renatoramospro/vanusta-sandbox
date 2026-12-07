#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcn94yn-9v3t1u====="
(
  set -e
  python 'simulate_hardening.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcn94yn-9v3t1u exit=${code}====="
exit "$code"
