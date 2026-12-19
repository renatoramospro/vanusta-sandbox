#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuyyvt4-h1fvef====="
(
  set -e
  python 'cha_engine_secure.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuyyvt4-h1fvef exit=${code}====="
exit "$code"
