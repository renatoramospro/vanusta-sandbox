#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2voujm-fit51h====="
(
  set -e
  python 'policy_validator_ast.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2voujm-fit51h exit=${code}====="
exit "$code"
