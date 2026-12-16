#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqcuxrs-0m0o2j====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqcuxrs-0m0o2j exit=${code}====="
exit "$code"
