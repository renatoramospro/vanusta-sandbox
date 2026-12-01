#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4n0ldr-b10gww====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4n0ldr-b10gww exit=${code}====="
exit "$code"
