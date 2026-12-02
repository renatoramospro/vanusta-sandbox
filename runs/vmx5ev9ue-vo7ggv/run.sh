#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5ev9ue-vo7ggv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5ev9ue-vo7ggv exit=${code}====="
exit "$code"
