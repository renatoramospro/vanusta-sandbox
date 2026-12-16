#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpfqum3-1vs5tf====="
(
  set -e
  python 'jit_ssa.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpfqum3-1vs5tf exit=${code}====="
exit "$code"
