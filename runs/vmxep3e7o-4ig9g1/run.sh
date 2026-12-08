#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxep3e7o-4ig9g1====="
(
  set -e
  python 'context_test_executable.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxep3e7o-4ig9g1 exit=${code}====="
exit "$code"
