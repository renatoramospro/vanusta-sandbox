#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5anvoz-gqzpyv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5anvoz-gqzpyv exit=${code}====="
exit "$code"
