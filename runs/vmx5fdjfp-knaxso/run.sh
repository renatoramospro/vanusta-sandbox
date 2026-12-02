#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5fdjfp-knaxso====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5fdjfp-knaxso exit=${code}====="
exit "$code"
