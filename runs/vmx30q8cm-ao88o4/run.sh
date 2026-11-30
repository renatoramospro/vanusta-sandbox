#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx30q8cm-ao88o4====="
(
  set -e
  python 'latency_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx30q8cm-ao88o4 exit=${code}====="
exit "$code"
