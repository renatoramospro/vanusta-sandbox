#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2r6xd1-4tkhqp====="
(
  set -e
  python 'ci_checker.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2r6xd1-4tkhqp exit=${code}====="
exit "$code"
