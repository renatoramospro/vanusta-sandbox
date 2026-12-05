#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxao3svk-vura63====="
(
  set -e
  python 'mtls_test_real.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxao3svk-vura63 exit=${code}====="
exit "$code"
