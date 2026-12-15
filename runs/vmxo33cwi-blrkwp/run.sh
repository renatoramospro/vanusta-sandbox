#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo33cwi-blrkwp====="
(
  set -e
  python 'shadow_stack_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo33cwi-blrkwp exit=${code}====="
exit "$code"
