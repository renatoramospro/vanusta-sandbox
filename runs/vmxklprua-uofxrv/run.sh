#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxklprua-uofxrv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxklprua-uofxrv exit=${code}====="
exit "$code"
