#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxns9qi1-6yq2gt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxns9qi1-6yq2gt exit=${code}====="
exit "$code"
