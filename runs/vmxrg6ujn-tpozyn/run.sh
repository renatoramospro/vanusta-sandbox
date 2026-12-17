#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrg6ujn-tpozyn====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrg6ujn-tpozyn exit=${code}====="
exit "$code"
