#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq4i8cr-tgcdeg====="
(
  set -e
  python 'experiment_cha.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq4i8cr-tgcdeg exit=${code}====="
exit "$code"
