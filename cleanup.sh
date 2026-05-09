#!/bin/bash
cd "e:/9 may capstone project/smart-expense-tracker"
git rm --cached push.sh push2.sh check.sh 2>/dev/null || true
git rm -f push.sh push2.sh check.sh 2>/dev/null || true
git add -A
git commit -m "chore: remove temporary push scripts"
git push origin main
