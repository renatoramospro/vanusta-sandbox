#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2whvg0-uyjsqr====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2whvg0-uyjsqr exit=${code}====="
exit "$code"
