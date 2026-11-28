#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx0p385b-hx8inj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx0p385b-hx8inj exit=${code}====="
exit "$code"
