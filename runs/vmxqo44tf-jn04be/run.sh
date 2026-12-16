#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqo44tf-jn04be====="
(
  set -e
  python 'licm_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqo44tf-jn04be exit=${code}====="
exit "$code"
