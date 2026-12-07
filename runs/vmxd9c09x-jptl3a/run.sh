#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd9c09x-jptl3a====="
(
  set -e
  python 'simulation_physical_revised.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd9c09x-jptl3a exit=${code}====="
exit "$code"
