#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx57ox72-02k3fu====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx57ox72-02k3fu exit=${code}====="
exit "$code"
