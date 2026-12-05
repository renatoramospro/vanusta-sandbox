#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxawcm49-zpv3kx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxawcm49-zpv3kx exit=${code}====="
exit "$code"
