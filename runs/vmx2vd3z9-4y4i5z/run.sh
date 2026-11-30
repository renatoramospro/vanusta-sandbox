#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2vd3z9-4y4i5z====="
(
  set -e
  python 'policy_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2vd3z9-4y4i5z exit=${code}====="
exit "$code"
