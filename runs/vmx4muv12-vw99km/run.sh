#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4muv12-vw99km====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4muv12-vw99km exit=${code}====="
exit "$code"
