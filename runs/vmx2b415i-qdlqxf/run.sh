#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2b415i-qdlqxf====="
(
  set -e
  python 'deadlock_model.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2b415i-qdlqxf exit=${code}====="
exit "$code"
