#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcsq2uf-ivwbe0====="
(
  set -e
  python 'ota_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcsq2uf-ivwbe0 exit=${code}====="
exit "$code"
