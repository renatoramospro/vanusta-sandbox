#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxm83z13-e6lxv5====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxm83z13-e6lxv5 exit=${code}====="
exit "$code"
