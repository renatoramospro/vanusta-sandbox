#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxetdv2f-61ilpg====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxetdv2f-61ilpg exit=${code}====="
exit "$code"
