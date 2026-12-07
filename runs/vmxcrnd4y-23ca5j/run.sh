#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcrnd4y-23ca5j====="
(
  set -e
  python 'ota_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcrnd4y-23ca5j exit=${code}====="
exit "$code"
