#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkx2tef-hcfqdl====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkx2tef-hcfqdl exit=${code}====="
exit "$code"
