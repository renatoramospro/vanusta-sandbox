#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd90gk6-2l8r6q====="
(
  set -e
  python 'simulation_physical.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd90gk6-2l8r6q exit=${code}====="
exit "$code"
