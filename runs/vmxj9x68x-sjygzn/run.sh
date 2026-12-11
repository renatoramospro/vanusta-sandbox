#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj9x68x-sjygzn====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj9x68x-sjygzn exit=${code}====="
exit "$code"
