#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr2kvpm-0h0ozr====="
(
  set -e
  python 'dce_engine_v3.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr2kvpm-0h0ozr exit=${code}====="
exit "$code"
