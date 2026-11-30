#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx35ruby-87xxvz====="
(
  set -e
  python 'prototype_scanner.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx35ruby-87xxvz exit=${code}====="
exit "$code"
