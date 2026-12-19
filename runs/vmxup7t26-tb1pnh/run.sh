#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxup7t26-tb1pnh====="
(
  set -e
  python 'dse_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxup7t26-tb1pnh exit=${code}====="
exit "$code"
