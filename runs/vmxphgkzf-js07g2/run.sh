#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxphgkzf-js07g2====="
(
  set -e
  python 'jit_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxphgkzf-js07g2 exit=${code}====="
exit "$code"
