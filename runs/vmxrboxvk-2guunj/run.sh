#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrboxvk-2guunj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrboxvk-2guunj exit=${code}====="
exit "$code"
