#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuybp22-h29o6a====="
(
  set -e
  python 'cha_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuybp22-h29o6a exit=${code}====="
exit "$code"
