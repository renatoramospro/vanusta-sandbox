#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpkglvg-0iv50n====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpkglvg-0iv50n exit=${code}====="
exit "$code"
