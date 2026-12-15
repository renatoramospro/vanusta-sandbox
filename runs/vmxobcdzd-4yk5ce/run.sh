#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxobcdzd-4yk5ce====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxobcdzd-4yk5ce exit=${code}====="
exit "$code"
