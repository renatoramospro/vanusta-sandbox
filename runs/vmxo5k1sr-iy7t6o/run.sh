#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo5k1sr-iy7t6o====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo5k1sr-iy7t6o exit=${code}====="
exit "$code"
