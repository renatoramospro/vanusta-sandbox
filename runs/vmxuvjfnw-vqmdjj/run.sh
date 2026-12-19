#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuvjfnw-vqmdjj====="
(
  set -e
  python 'lsra_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuvjfnw-vqmdjj exit=${code}====="
exit "$code"
