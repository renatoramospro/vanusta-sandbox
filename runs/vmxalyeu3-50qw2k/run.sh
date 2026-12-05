#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxalyeu3-50qw2k====="
(
  set -e
  python 'rate_limiter.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxalyeu3-50qw2k exit=${code}====="
exit "$code"
