#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxppe0dc-sxzxvr====="
(
  set -e
  python 'ssa_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxppe0dc-sxzxvr exit=${code}====="
exit "$code"
