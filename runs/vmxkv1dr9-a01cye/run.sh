#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkv1dr9-a01cye====="
(
  set -e
  python 'energy_optimizer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkv1dr9-a01cye exit=${code}====="
exit "$code"
