#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqr44ba-7t8q90====="
(
  set -e
  python 'llvm_cost_model.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqr44ba-7t8q90 exit=${code}====="
exit "$code"
