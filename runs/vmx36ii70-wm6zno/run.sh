#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx36ii70-wm6zno====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx36ii70-wm6zno exit=${code}====="
exit "$code"
