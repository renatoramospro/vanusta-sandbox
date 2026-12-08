#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxebdfzb-tk1ywv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxebdfzb-tk1ywv exit=${code}====="
exit "$code"
