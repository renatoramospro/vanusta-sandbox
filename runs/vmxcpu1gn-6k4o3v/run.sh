#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcpu1gn-6k4o3v====="
(
  set -e
  python 'boot_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcpu1gn-6k4o3v exit=${code}====="
exit "$code"
