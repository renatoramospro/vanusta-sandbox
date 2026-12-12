#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjnynp1-4zvc9o====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjnynp1-4zvc9o exit=${code}====="
exit "$code"
