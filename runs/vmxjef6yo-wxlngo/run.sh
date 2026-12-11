#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjef6yo-wxlngo====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjef6yo-wxlngo exit=${code}====="
exit "$code"
