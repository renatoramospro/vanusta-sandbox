#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd76re6-zsoi5x====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd76re6-zsoi5x exit=${code}====="
exit "$code"
