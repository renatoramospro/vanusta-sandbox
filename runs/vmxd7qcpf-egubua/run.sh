#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd7qcpf-egubua====="
(
  set -e
  python 'simulation_final.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd7qcpf-egubua exit=${code}====="
exit "$code"
