#!/bin/bash
cd "e:/9 may capstone project/smart-expense-tracker"
git rm -f cleanup.sh 2>/dev/null || true
git add -A
git commit -m "chore: remove all temp scripts" 2>/dev/null || echo "nothing to commit"
git push origin main
