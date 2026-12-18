#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxt2t3uk-uxct5s====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxt2t3uk-uxct5s exit=${code}====="
exit "$code"
