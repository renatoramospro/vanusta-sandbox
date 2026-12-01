#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4q6yix-sb6ngh====="
(
  set -e
  python 'mock_server.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4q6yix-sb6ngh exit=${code}====="
exit "$code"
