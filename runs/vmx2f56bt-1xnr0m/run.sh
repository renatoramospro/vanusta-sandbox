#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2f56bt-1xnr0m====="
(
  set -e
  python 'cache_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2f56bt-1xnr0m exit=${code}====="
exit "$code"
