# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Repository Overview

This repository holds shared Markdown rule files that other projects load into Claude and other agents. It has no code, build, lint or test commands. The deliverables are the files under `rules/`. Every change to them MUST follow the authoring rules below.

# Rule File Authoring Rules

This section details a set of rules that apply to every rule or skill written for Claude, such as `CLAUDE.md` or any file of project rules. They keep rule files short, clear and reliably followed. MUST, SHOULD and MUST NOT carry their usual meaning.

## Rule 1: Give each file one topic

A rule file covers one subject, such as API design, GraphQL modelling or data modelling.

- Name the file after its topic, such as `graphql_rules.md`, and place it under `rules/<artefact>/<phase>/`.
- Refer to another rule file by its repo path, such as `rules/api/design/general_rules.md`.
- Split a file that covers two subjects.
- Put rules that apply everywhere in a general file. Put technology-specific rules in their own files.
- Do not repeat a rule in several files. Point to the file that owns it.

## Rule 2: State the scope at the top

Open each file with a short paragraph that says what the rules cover, when they apply and how they relate to other files.

- Say which tasks and technologies are in scope.
- Say which file wins when two files conflict (Rule 6).
- Define the meaning of MUST, SHOULD and MUST NOT once.

## Rule 3: Write short, direct, testable rules

Claude follows a clear instruction better than a vague one.

- Use the imperative: "Use UUIDs for every identifier."
- Make each rule checkable. Another person should be able to say whether code or output obeys it.
- Avoid vague words such as "appropriate", "good", "clean" and "where possible", unless you define them.
- Write one rule per sentence or bullet.
- Use short sentences and plain words.
- Do not write rules that only repeat what Claude already does by default.

## Rule 4: Say what to do, not only what to avoid

- State the wanted behaviour first. Add the prohibition second.
- Do not write "Don't use X" alone. Say what to use instead.
- Give the reason where it is not obvious. A rule with a reason is applied more sensibly in edge cases.

## Rule 5: Show examples

An example removes doubt faster than a paragraph.

- Add one short example of correct use for each rule that could be read two ways.
- Show a wrong example only when the mistake is common. Label it clearly.
- Keep examples realistic and in the project's own domain and naming style.
- Keep examples small. Long examples cost space and are copied literally.
- Use code blocks for code, schemas and formats.

## Rule 6: Set priorities and resolve conflicts

- Give each rule a level: MUST, SHOULD or MAY.
- Reserve MUST for rules that cannot be broken. If everything is a MUST, nothing stands out.
- State the order of precedence between files, such as "general principles win over technology-specific rules".
- Say whether a rule can be broken and who may approve an exception.
- Do not leave two rules that contradict each other. Fix the conflict at the source.

## Rule 7: Keep the file short

Every rule uses up Claude's attention. A long file dilutes the rules that matter.

- Keep an always-loaded file under 200 lines.
- Keep a topic file under 500 lines. Split it by topic if it grows beyond that.
- Keep each rule to one or two sentences, or about 300 characters.
- Keep each example under 15 lines.
- Include only rules that change Claude's behaviour.
- Put the most important rules first.
- Remove rules that are never relevant, duplicated or obsolete.
- Link to long reference material instead of pasting it in.
- Treat the limits as triggers for review. If a file passes a limit, split or trim it, and record the reason if you keep it as it is.

## Rule 8: Structure the file for scanning

- Use a clear heading hierarchy. Number the rules so that others can refer to them.
- Give each heading a meaningful name, such as "Rule 4: Commands are asynchronous".
- Use plain Markdown. Do not use decoration that adds no meaning.
- Use bullets for parallel items, and tables for comparisons or mappings.
- Use prose for reasoning that needs a sentence or two.
- Keep paragraphs short.

## Rule 9: Load rules only where they apply

- Scope a file to the folders, file types or tasks it covers, where the tool supports it.
- Keep always-loaded files to rules that apply to every task.
- Put technology-specific rules in files that load only for that technology.
- Keep project-wide facts, such as build commands and conventions, in the main project file.

## Rule 10: Use consistent terms

- Use one word for one concept throughout a file and across files.
- Define a term the first time it appears if it could be misread.
- Use the same spelling, case convention, date format and units as the project.
- Refer to other rules by number or file name, not by "the rule above".

## Rule 11: Keep content safe and appropriate

- Never put secrets, passwords, keys or personal data in a rule file.
- Do not include confidential details that the file does not need.
- Do not include instructions that bypass security, review or approval steps.
- Assume the file will be read by many people and stored in source control.

## Rule 12: Test the rules

A rule is only good if Claude follows it.

- After writing or changing a file, give Claude a realistic task and check the result against each rule.
- If a rule is ignored, make it shorter, more specific or higher priority. Add an example. Check whether another rule contradicts it.
- If a rule is applied too broadly, narrow its scope or add the exception.
- Re-test after every substantial change.

## Rule 13: Maintain the file

- Keep rule files in source control and review every change like code.
- Give the file an owner.
- Record the reason for each change in the commit message.
- Review the file regularly. Remove rules that are obsolete or no longer matter.
- When Claude makes the same mistake twice, add or sharpen a rule. When a rule never changes the result, remove it.
- When a rule changes, update every file that refers to it.


# Folder Structure

Rule files live at `rules/<artefact>/<phase>/<topic>_rules.md`.

The first level under `rules/` names the type of artefact the rules apply to:

- `api`: Application Programming Interfaces
- `data`: Data models

The second level names the phase of the authoring process the rules apply to:

- `design`: Design and modelling principles
- `implementation`: Implementation guidelines, conventions and standards (no files yet)

Each phase folder has one `general_rules.md` and one file per technology: `graphql_rules.md`, `openapi_rules.md`, `protobuf_rules.md`.

# Precedence Between Files

- `rules/api/design/general_rules.md` is the root file. It defines MUST, SHOULD and MAY, and owns the rules on UUIDs, ISO 8601, naming suffixes, money and errors.
- Technology files apply a general file to one technology. The general file wins in any conflict.
- `rules/data/design/general_rules.md` defers to `rules/api/design/general_rules.md` for identifiers, dates and money.
- When you change a rule owned by a general file, check every file that refers to it (Rule 13).