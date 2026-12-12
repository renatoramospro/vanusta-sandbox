#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxktux3i-qwr04i====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxktux3i-qwr04i exit=${code}====="
exit "$code"
