#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxai7ayv-2onp9r====="
(
  set -e
  python 'transaction_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxai7ayv-2onp9r exit=${code}====="
exit "$code"
