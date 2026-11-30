#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3dneag-fbaz33====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3dneag-fbaz33 exit=${code}====="
exit "$code"
