#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxor7efi-8r4v9l====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxor7efi-8r4v9l exit=${code}====="
exit "$code"
