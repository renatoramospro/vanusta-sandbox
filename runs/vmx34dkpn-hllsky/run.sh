#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx34dkpn-hllsky====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx34dkpn-hllsky exit=${code}====="
exit "$code"
