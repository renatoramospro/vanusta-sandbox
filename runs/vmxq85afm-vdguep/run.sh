#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq85afm-vdguep====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq85afm-vdguep exit=${code}====="
exit "$code"
