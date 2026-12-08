# ADR 0001: Score the human's prompting

- Status: Accepted
- Date: 2026-12-08
- Deciders: practice maintainer

## Context

A session log contains the human's prompts and the harness and model behavior. The product is a critique of prompting practice.

## Decision

The critique scores the human's prompting only. Model replies, tool calls, and tool output are evidence of what the human did next. They are not a second score. A fact the log never stored is a logging limit and must not lower a section.

## Consequences

Steering scores whether the next human prompt corrected a failure. The failure itself stays off the headline rung (ADR 0008). Task success is context, not the score.
