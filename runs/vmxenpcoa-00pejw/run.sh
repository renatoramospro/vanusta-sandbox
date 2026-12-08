#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxenpcoa-00pejw====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxenpcoa-00pejw exit=${code}====="
exit "$code"
