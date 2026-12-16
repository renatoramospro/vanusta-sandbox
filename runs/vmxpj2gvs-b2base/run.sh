#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpj2gvs-b2base====="
(
  set -e
  python 'jit_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpj2gvs-b2base exit=${code}====="
exit "$code"
