# By hand, then the agent

Fill this in during Module 2.3.

## What I did by hand
First, I started my own repository, followed by making the first commit. I then pushed the repository to GitHub to make it public. Next, I started a branch and created a pull request. Shortly after, I created a conflict on purpose and resolved that conflict manually.
## What the agent did
Git commands, in order (read-only checks left out):

1. git init -b main
2. git add README.md
3. git commit -> 27b4f3a "Initial commit: add README"
4. git remote add origin https://github.com/willhauser14/Module-2.3.git
5. git push -u origin main
6. git switch -c update-readme
7. git add README.md
8. git commit -> 5999281 "Add purpose section to README"
9. git push -u origin update-readme

In between, only checks were run: status, log, show, remote -v, ls-remote and config --get-regexp.

Files: README.md was created and later edited. git init also created the .git/ folder.

## One thing the agent could have done better, and what I changed
```diff
 # agent-practice
 
 A practice repository.
+
+## Purpose
+
+This repository is for practicing the Git workflow: committing, branching, pushing, and opening pull requests.
```
I read the diff in the Files Changed tab of my pull request. Only readme.md was changed, with four added lines. There was nothing deleted. I told the agent to change the file and commit the change. As a result, it decided to include a Purpose section and wrote it itself. However, it could have done better by including merging in the list of steps, since this was a crucial part of the workflow. I decided to leave it as is, because its written statement still holds true.
If you found nothing to correct, show the diff you read and say what you checked in it.

## What I would check first next time
I would read the diff before merging, not after. I opened the Files changed tab once the pull request was already merged. Asny potential mistakes would have been on the main. Next time, I would first check the page then whether the agent addeded anything I didn't ask for. I could also always add more detail in my instructions. 