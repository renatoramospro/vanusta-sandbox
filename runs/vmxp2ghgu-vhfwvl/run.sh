#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp2ghgu-vhfwvl====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp2ghgu-vhfwvl exit=${code}====="
exit "$code"
