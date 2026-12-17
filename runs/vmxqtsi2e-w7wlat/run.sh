#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqtsi2e-w7wlat====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqtsi2e-w7wlat exit=${code}====="
exit "$code"
