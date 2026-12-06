#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbceyvj-clval5====="
(
  set -e
  python 'inventory_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbceyvj-clval5 exit=${code}====="
exit "$code"
