#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcs2zcl-36c54k====="
(
  set -e
  python 'ota_validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcs2zcl-36c54k exit=${code}====="
exit "$code"
