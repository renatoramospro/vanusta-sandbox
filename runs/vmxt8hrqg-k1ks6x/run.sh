#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxt8hrqg-k1ks6x====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxt8hrqg-k1ks6x exit=${code}====="
exit "$code"
