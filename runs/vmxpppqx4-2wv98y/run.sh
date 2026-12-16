#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpppqx4-2wv98y====="
(
  set -e
  python 'ssa_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpppqx4-2wv98y exit=${code}====="
exit "$code"
