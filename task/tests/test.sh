#!/bin/bash
#
# Runs inside the SHARED environment image (environment/Dockerfile) — canonical TB2
# has no separate verifier image. pytest is baked into environment/Dockerfile, so
# nothing is installed or downloaded here; verify-time setup is rejected by the
# static checks.
#
# Harbor overlays tests/ at /tests only at verify time, which is why the expected
# answer, the expected tree and the pristine registry live here and never in
# environment/. --ctrf writes a standard JSON report; write 1/0 to
# /logs/verifier/reward.txt.
pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA

if [ $? -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
