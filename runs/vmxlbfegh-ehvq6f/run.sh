#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlbfegh-ehvq6f====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlbfegh-ehvq6f exit=${code}====="
exit "$code"
