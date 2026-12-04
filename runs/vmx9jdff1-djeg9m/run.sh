#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9jdff1-djeg9m====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'psutil'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9jdff1-djeg9m exit=${code}====="
exit "$code"
