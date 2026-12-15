#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp7i5hz-q42tkt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp7i5hz-q42tkt exit=${code}====="
exit "$code"
