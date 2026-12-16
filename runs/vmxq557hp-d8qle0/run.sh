#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq557hp-d8qle0====="
(
  set -e
  python 'cha_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq557hp-d8qle0 exit=${code}====="
exit "$code"
