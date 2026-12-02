#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5gsuhz-7upqg7====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5gsuhz-7upqg7 exit=${code}====="
exit "$code"
