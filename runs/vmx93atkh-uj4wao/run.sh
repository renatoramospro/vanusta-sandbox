#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx93atkh-uj4wao====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx93atkh-uj4wao exit=${code}====="
exit "$code"
