#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3fsl5b-9drf8t====="
(
  set -e
  python 'runtime_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3fsl5b-9drf8t exit=${code}====="
exit "$code"
