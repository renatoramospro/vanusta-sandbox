#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc5sh61-wyqztc====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc5sh61-wyqztc exit=${code}====="
exit "$code"
