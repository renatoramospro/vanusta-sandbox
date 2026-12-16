#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpectvy-rrosln====="
(
  set -e
  python 'instrumenter.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpectvy-rrosln exit=${code}====="
exit "$code"
