#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4gsl3h-mhpq4h====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4gsl3h-mhpq4h exit=${code}====="
exit "$code"
