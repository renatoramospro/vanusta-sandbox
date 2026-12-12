#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkw7ztr-sawzf7====="
(
  set -e
  python 'energy_optimizer_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkw7ztr-sawzf7 exit=${code}====="
exit "$code"
