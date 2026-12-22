---
name: write-rule-file
description: Write, review or revise a rule file, skill or plugin for Claude Code or GitHub Copilot, such as CLAUDE.md, a .claude/rules file or a SKILL.md, so that it is short, testable and reliably followed.
---

# Write a rule file

This skill applies the authoring rules in [authoring_rules.md](authoring_rules.md). Read that file before you start.

## Step 1: Write or revise

Write the file so it meets every authoring rule. Put the scope paragraph first (Rule 2) and the most important rules next (Rule 7).

## Step 2: Check the limits

Count the file's lines and the length of each rule and example against Rule 7. Split or trim anything over a limit, or state the reason for keeping it.

## Step 3: Check every rule

Check the file against each of the numbered authoring rules and fix every breach. When you only review a file, report each breach with its authoring rule number and a suggested fix instead of editing.

## Step 4: Propose a test

Rule 12 requires a test. End with one realistic task that would show whether Claude follows the new or changed rules.
