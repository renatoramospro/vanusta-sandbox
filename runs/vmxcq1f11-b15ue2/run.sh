#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcq1f11-b15ue2====="
(
  set -e
  python 'boot_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcq1f11-b15ue2 exit=${code}====="
exit "$code"
