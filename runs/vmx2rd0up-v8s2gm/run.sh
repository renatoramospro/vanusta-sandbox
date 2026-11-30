#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2rd0up-v8s2gm====="
(
  set -e
  python 'ci_checker.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2rd0up-v8s2gm exit=${code}====="
exit "$code"
