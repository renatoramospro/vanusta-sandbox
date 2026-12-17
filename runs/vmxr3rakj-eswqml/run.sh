#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr3rakj-eswqml====="
(
  set -e
  python 'tbaa_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr3rakj-eswqml exit=${code}====="
exit "$code"
