#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp4lo8v-c6fgo4====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp4lo8v-c6fgo4 exit=${code}====="
exit "$code"
