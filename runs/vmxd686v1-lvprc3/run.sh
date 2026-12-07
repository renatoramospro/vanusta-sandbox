#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd686v1-lvprc3====="
(
  set -e
  python 'simulation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd686v1-lvprc3 exit=${code}====="
exit "$code"
