#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx254mqs-hum8wm====="
(
  set -e
  python 'vm_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx254mqs-hum8wm exit=${code}====="
exit "$code"
