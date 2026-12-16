#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq3fkxe-yeemta====="
(
  set -e
  python 'branch_optimizer_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq3fkxe-yeemta exit=${code}====="
exit "$code"
