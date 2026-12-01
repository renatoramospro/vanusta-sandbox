#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4zjq23-u4wsdl====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4zjq23-u4wsdl exit=${code}====="
exit "$code"
