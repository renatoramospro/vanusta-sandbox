#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx32lse8-wbqmhm====="
(
  set -e
  python 'validate_consistency.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx32lse8-wbqmhm exit=${code}====="
exit "$code"
