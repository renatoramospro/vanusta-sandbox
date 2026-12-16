#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq1ac4d-1vz4gc====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq1ac4d-1vz4gc exit=${code}====="
exit "$code"
