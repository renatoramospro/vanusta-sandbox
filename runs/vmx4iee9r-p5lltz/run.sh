#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4iee9r-p5lltz====="
(
  set -e
  python 'transaction_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4iee9r-p5lltz exit=${code}====="
exit "$code"
