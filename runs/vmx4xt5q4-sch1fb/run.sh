#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4xt5q4-sch1fb====="
(
  set -e
  python 'serializer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4xt5q4-sch1fb exit=${code}====="
exit "$code"
