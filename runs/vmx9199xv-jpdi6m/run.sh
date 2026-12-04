#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9199xv-jpdi6m====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9199xv-jpdi6m exit=${code}====="
exit "$code"
