#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaqzlts-h8uq6m====="
(
  set -e
  python 'integrity_check.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaqzlts-h8uq6m exit=${code}====="
exit "$code"
