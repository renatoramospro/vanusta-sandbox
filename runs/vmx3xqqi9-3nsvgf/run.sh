#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3xqqi9-3nsvgf====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'PyYAML'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3xqqi9-3nsvgf exit=${code}====="
exit "$code"
