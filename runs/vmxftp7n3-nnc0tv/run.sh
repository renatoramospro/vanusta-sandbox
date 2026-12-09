#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxftp7n3-nnc0tv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxftp7n3-nnc0tv exit=${code}====="
exit "$code"
