#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnj4nn9-b9970f====="
(
  set -e
  python 'lsm_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnj4nn9-b9970f exit=${code}====="
exit "$code"
