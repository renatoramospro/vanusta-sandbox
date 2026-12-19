#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuvbou9-3mcx3q====="
(
  set -e
  python 'lsra_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuvbou9-3mcx3q exit=${code}====="
exit "$code"
