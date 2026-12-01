#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4iwo10-1it397====="
(
  set -e
  python 'retention_policy.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4iwo10-1it397 exit=${code}====="
exit "$code"
