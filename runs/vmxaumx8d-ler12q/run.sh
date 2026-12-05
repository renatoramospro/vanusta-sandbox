#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaumx8d-ler12q====="
(
  set -e
  python 'integrity_check.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaumx8d-ler12q exit=${code}====="
exit "$code"
