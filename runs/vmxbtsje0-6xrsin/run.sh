#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbtsje0-6xrsin====="
(
  set -e
  python 'update_client.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbtsje0-6xrsin exit=${code}====="
exit "$code"
