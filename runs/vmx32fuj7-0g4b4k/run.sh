#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx32fuj7-0g4b4k====="
(
  set -e
  python 'simulate_load.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx32fuj7-0g4b4k exit=${code}====="
exit "$code"
