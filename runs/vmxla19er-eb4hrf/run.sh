#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxla19er-eb4hrf====="
(
  set -e
  python 'search_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxla19er-eb4hrf exit=${code}====="
exit "$code"
