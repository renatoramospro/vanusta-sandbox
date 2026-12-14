#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxno7fvf-dfb112====="
(
  set -e
  python 'infer_hm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxno7fvf-dfb112 exit=${code}====="
exit "$code"
