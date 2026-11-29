#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx29ty64-ib7rkh====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx29ty64-ib7rkh exit=${code}====="
exit "$code"
