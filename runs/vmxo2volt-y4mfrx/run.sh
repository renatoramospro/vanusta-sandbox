#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo2volt-y4mfrx====="
(
  set -e
  python 'shadow_stack_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo2volt-y4mfrx exit=${code}====="
exit "$code"
