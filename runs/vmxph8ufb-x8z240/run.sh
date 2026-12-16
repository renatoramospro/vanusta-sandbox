#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxph8ufb-x8z240====="
(
  set -e
  python 'jit_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxph8ufb-x8z240 exit=${code}====="
exit "$code"
