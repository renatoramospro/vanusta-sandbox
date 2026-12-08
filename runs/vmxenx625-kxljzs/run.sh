#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxenx625-kxljzs====="
(
  set -e
  python 'simulation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxenx625-kxljzs exit=${code}====="
exit "$code"
