#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqxv4s0-vqaa1l====="
(
  set -e
  python 'ilp_analyzer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqxv4s0-vqaa1l exit=${code}====="
exit "$code"
