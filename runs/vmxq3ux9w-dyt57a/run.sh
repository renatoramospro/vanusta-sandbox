#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq3ux9w-dyt57a====="
(
  set -e
  python 'branch_optimizer_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq3ux9w-dyt57a exit=${code}====="
exit "$code"
