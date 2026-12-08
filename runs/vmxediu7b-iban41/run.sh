#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxediu7b-iban41====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'numpy' 'scikit-learn'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxediu7b-iban41 exit=${code}====="
exit "$code"
