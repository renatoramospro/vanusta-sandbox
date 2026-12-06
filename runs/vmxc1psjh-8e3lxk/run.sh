#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc1psjh-8e3lxk====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc1psjh-8e3lxk exit=${code}====="
exit "$code"
