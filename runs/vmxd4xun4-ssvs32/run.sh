#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd4xun4-ssvs32====="
(
  set -e
  python 'memory_mitigation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd4xun4-ssvs32 exit=${code}====="
exit "$code"
