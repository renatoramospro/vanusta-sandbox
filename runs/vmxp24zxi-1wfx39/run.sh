#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp24zxi-1wfx39====="
(
  set -e
  python 'jit_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp24zxi-1wfx39 exit=${code}====="
exit "$code"
