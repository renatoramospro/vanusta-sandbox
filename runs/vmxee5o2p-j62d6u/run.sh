#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxee5o2p-j62d6u====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxee5o2p-j62d6u exit=${code}====="
exit "$code"
