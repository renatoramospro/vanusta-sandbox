#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx99q7h2-l5l6xx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx99q7h2-l5l6xx exit=${code}====="
exit "$code"
