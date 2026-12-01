#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4z0itb-syuptd====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4z0itb-syuptd exit=${code}====="
exit "$code"
