#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlca89h-k3nxfu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlca89h-k3nxfu exit=${code}====="
exit "$code"
