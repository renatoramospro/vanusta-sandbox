#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl6hxmd-co3cut====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl6hxmd-co3cut exit=${code}====="
exit "$code"
