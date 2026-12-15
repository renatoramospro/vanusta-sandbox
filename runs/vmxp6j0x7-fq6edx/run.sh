#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp6j0x7-fq6edx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp6j0x7-fq6edx exit=${code}====="
exit "$code"
