#!/bin/bash
cd "e:/9 may capstone project/smart-expense-tracker"
git init
git config user.email "siddhucaa@github.com"
git config user.name "SIDDHARThMNC"
git add .
git commit -m "feat: complete smart expense tracker - logs in MongoDB, 29 tests passing, Docker, CI/CD"
git branch -M main
git remote add origin https://github.com/SIDDHARThMNC/9-may-capstone-project.git
git push -u origin main
