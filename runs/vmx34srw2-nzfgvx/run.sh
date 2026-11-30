#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx34srw2-nzfgvx====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx34srw2-nzfgvx exit=${code}====="
exit "$code"
