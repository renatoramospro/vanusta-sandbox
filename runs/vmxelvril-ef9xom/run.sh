#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxelvril-ef9xom====="
(
  set -e
  python 'gateway_logic_refined.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxelvril-ef9xom exit=${code}====="
exit "$code"
