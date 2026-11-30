#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3fmkwu-8m86p9====="
(
  set -e
  python 'runtime_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3fmkwu-8m86p9 exit=${code}====="
exit "$code"
