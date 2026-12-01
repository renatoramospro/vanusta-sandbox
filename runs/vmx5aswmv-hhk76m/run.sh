#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5aswmv-hhk76m====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5aswmv-hhk76m exit=${code}====="
exit "$code"
