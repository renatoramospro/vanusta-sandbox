#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl9po94-z48bhb====="
(
  set -e
  python 'search_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl9po94-z48bhb exit=${code}====="
exit "$code"
