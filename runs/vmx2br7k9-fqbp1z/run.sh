#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2br7k9-fqbp1z====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2br7k9-fqbp1z exit=${code}====="
exit "$code"
