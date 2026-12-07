#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd1ak7z-l3mfth====="
(
  set -e
  python 'compliance_mapper.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd1ak7z-l3mfth exit=${code}====="
exit "$code"
