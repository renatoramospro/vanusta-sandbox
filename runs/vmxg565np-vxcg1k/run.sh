#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxg565np-vxcg1k====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxg565np-vxcg1k exit=${code}====="
exit "$code"
