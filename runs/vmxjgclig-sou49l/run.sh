#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjgclig-sou49l====="
(
  set -e
  python 'simulation_adversarial.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjgclig-sou49l exit=${code}====="
exit "$code"
