#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjr2hll-qu7qb8====="
(
  set -e
  python 'simulation_resource.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjr2hll-qu7qb8 exit=${code}====="
exit "$code"
