#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4o6uvs-4r7nnu====="
(
  set -e
  python 'policy_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4o6uvs-4r7nnu exit=${code}====="
exit "$code"
