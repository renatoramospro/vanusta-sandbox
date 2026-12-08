#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxetpkl1-dp0qb1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxetpkl1-dp0qb1 exit=${code}====="
exit "$code"
