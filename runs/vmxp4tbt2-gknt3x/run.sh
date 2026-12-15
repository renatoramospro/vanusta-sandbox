#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp4tbt2-gknt3x====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp4tbt2-gknt3x exit=${code}====="
exit "$code"
