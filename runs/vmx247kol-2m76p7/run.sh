#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx247kol-2m76p7====="
(
  set -e
  python 'migration_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx247kol-2m76p7 exit=${code}====="
exit "$code"
