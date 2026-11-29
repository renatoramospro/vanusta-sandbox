#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx24yt7r-518par====="
(
  set -e
  python 'vm_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx24yt7r-518par exit=${code}====="
exit "$code"
