#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl7khpd-dxmrnn====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl7khpd-dxmrnn exit=${code}====="
exit "$code"
