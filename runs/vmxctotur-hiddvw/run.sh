#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxctotur-hiddvw====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxctotur-hiddvw exit=${code}====="
exit "$code"
