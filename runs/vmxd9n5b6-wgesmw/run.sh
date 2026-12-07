#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd9n5b6-wgesmw====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd9n5b6-wgesmw exit=${code}====="
exit "$code"
