#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx950g4y-3tq0co====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'networkx'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx950g4y-3tq0co exit=${code}====="
exit "$code"
