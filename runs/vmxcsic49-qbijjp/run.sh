#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcsic49-qbijjp====="
(
  set -e
  python 'ota_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcsic49-qbijjp exit=${code}====="
exit "$code"
