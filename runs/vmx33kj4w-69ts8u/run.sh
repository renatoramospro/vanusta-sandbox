#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx33kj4w-69ts8u====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx33kj4w-69ts8u exit=${code}====="
exit "$code"
