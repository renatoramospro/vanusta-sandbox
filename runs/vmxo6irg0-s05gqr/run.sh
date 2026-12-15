#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo6irg0-s05gqr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo6irg0-s05gqr exit=${code}====="
exit "$code"
