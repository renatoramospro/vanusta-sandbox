#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr0rg4e-pep7u6====="
(
  set -e
  python 'profiler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr0rg4e-pep7u6 exit=${code}====="
exit "$code"
