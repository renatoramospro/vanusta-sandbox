#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaium0i-5c28vo====="
(
  set -e
  python 'transaction_validator_secure.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaium0i-5c28vo exit=${code}====="
exit "$code"
