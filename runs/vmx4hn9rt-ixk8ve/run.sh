#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4hn9rt-ixk8ve====="
(
  set -e
  python 'dependency_resolver.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4hn9rt-ixk8ve exit=${code}====="
exit "$code"
