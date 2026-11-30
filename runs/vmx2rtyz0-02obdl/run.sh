#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2rtyz0-02obdl====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2rtyz0-02obdl exit=${code}====="
exit "$code"
