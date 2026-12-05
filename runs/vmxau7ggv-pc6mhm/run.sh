#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxau7ggv-pc6mhm====="
(
  set -e
  python 'integrity_check.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxau7ggv-pc6mhm exit=${code}====="
exit "$code"
