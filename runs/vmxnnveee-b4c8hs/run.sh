#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnnveee-b4c8hs====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnnveee-b4c8hs exit=${code}====="
exit "$code"
