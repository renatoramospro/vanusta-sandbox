#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpve3do-p0bt44====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpve3do-p0bt44 exit=${code}====="
exit "$code"
