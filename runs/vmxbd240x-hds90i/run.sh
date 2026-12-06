#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbd240x-hds90i====="
(
  set -e
  python 'inventory_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbd240x-hds90i exit=${code}====="
exit "$code"
