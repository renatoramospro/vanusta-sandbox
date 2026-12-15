#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp9j3ct-efdk2a====="
(
  set -e
  python 'jit_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp9j3ct-efdk2a exit=${code}====="
exit "$code"
