#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5dk0ze-s3dk6t====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5dk0ze-s3dk6t exit=${code}====="
exit "$code"
