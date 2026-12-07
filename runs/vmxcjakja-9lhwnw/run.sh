#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcjakja-9lhwnw====="
(
  set -e
  python 'auth_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcjakja-9lhwnw exit=${code}====="
exit "$code"
