#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxudn2ih-jv8k3m====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxudn2ih-jv8k3m exit=${code}====="
exit "$code"
