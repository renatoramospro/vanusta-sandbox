#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaofi4e-76o91q====="
(
  set -e
  python 'mtls_test_real.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaofi4e-76o91q exit=${code}====="
exit "$code"
