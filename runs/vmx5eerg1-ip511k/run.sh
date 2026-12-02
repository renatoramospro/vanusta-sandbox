#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5eerg1-ip511k====="
(
  set -e
  python 'cpu_util_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5eerg1-ip511k exit=${code}====="
exit "$code"
