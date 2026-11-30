#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx35i7ju-2i0y9z====="
(
  set -e
  python 'prototype_scanner.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx35i7ju-2i0y9z exit=${code}====="
exit "$code"
