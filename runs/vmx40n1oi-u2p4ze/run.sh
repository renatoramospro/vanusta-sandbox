#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx40n1oi-u2p4ze====="
(
  set -e
  python 'saga_simulation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx40n1oi-u2p4ze exit=${code}====="
exit "$code"
