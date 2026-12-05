#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9ouflc-0czya3====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9ouflc-0czya3 exit=${code}====="
exit "$code"
