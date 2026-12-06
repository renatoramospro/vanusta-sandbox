#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbz1m31-58u929====="
(
  set -e
  python 'validation_service.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbz1m31-58u929 exit=${code}====="
exit "$code"
