#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeh9zm2-gz5urv====="
(
  set -e
  python 'fl_krum_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeh9zm2-gz5urv exit=${code}====="
exit "$code"
