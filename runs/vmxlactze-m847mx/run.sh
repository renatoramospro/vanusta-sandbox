#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlactze-m847mx====="
(
  set -e
  python 'search_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlactze-m847mx exit=${code}====="
exit "$code"
