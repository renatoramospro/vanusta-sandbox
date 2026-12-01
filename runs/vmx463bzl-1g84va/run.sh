#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx463bzl-1g84va====="
(
  set -e
  python 'impact_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx463bzl-1g84va exit=${code}====="
exit "$code"
