#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4xdqo3-cz13xh====="
(
  set -e
  python 'serializer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4xdqo3-cz13xh exit=${code}====="
exit "$code"
