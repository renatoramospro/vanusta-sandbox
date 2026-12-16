#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqj6kj8-x08trx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqj6kj8-x08trx exit=${code}====="
exit "$code"
