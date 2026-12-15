#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp9unly-5h3i0t====="
(
  set -e
  python 'jit_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp9unly-5h3i0t exit=${code}====="
exit "$code"
