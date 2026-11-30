#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx38c1nh-xjt6ym====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx38c1nh-xjt6ym exit=${code}====="
exit "$code"
