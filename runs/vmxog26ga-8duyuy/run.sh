#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxog26ga-8duyuy====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxog26ga-8duyuy exit=${code}====="
exit "$code"
