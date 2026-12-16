#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpibg30-omih3n====="
(
  set -e
  python 'jit_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpibg30-omih3n exit=${code}====="
exit "$code"
