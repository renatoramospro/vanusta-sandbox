#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx56wnam-ad85vv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx56wnam-ad85vv exit=${code}====="
exit "$code"
