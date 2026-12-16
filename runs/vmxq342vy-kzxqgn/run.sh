#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq342vy-kzxqgn====="
(
  set -e
  python 'branch_optimizer_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq342vy-kzxqgn exit=${code}====="
exit "$code"
