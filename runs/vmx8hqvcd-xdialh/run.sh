#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx8hqvcd-xdialh====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx8hqvcd-xdialh exit=${code}====="
exit "$code"
