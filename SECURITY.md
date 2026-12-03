# Security Policy

## Scope

This repository contains documentation, workflow prompts, and local developer helper scripts for AI coding agents. It does not distribute binaries or host runtime services.

## Never Commit Secrets or Credentials

When customizing or contributing to these skills, never include:

- App Store Connect API keys (`.p8` files, key IDs, issuer IDs)
- `FASTLANE_SESSION` cookies or Apple ID credentials
- Apple Developer Team IDs, personal phone numbers, or personal emails
- OpenAI, Railway, Sentry, or webhook tokens

## Reporting a Vulnerability or Accidental Leak

If you spot an accidental secret, unsafe shell command, or path-traversal bug in any bundled script, please open a GitHub issue (or private security advisory on GitHub) with minimal reproduction steps so it can be patched promptly.
