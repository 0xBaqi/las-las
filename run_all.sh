#!/bin/sh
# Every version against every buyer and wording. Safe to stop and restart.
set -a; [ -f .env ] && . ./.env; set +a
for m in ${MODES:-v1 v2 v4}; do python3 agent.py $m --wordings 0,1,2 || exit 1; done
echo ALL_DONE
