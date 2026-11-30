#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx35m5re-h5tgld====="
(
  set -e
  python 'prototype_scanner.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx35m5re-h5tgld exit=${code}====="
exit "$code"
