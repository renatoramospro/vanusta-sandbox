#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2vj3jc-fyyzsj====="
(
  set -e
  python 'policy_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2vj3jc-fyyzsj exit=${code}====="
exit "$code"
