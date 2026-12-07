#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcrfowp-adpqb3====="
(
  set -e
  python 'ota_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcrfowp-adpqb3 exit=${code}====="
exit "$code"
