#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxct5jg5-3bhoum====="
(
  set -e
  python 'ota_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxct5jg5-3bhoum exit=${code}====="
exit "$code"
