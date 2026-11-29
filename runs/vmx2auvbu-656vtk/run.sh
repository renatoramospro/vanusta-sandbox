#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2auvbu-656vtk====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2auvbu-656vtk exit=${code}====="
exit "$code"
