#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx243o2x-yw6z6c====="
(
  set -e
  python 'migration_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx243o2x-yw6z6c exit=${code}====="
exit "$code"
