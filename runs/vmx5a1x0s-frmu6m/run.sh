#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5a1x0s-frmu6m====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5a1x0s-frmu6m exit=${code}====="
exit "$code"
