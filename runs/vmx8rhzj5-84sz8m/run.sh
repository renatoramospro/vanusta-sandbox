#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx8rhzj5-84sz8m====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx8rhzj5-84sz8m exit=${code}====="
exit "$code"
