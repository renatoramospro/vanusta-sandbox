#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5e3f3o-kulfps====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5e3f3o-kulfps exit=${code}====="
exit "$code"
