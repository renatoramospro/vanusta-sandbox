#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr1q2a5-2zt2m7====="
(
  set -e
  python 'dce_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr1q2a5-2zt2m7 exit=${code}====="
exit "$code"
