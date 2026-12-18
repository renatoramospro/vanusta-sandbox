#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxsj39xh-kjbr6h====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxsj39xh-kjbr6h exit=${code}====="
exit "$code"
