# Security Policy

Macro AI Lab is a research workflow project. It should not be used to store API
keys, private datasets, trading credentials, or confidential policy documents in
the repository.

## Supported Versions

The `main` branch is the supported development branch.

## Reporting a Vulnerability

If you find a security issue, avoid posting credentials or exploit details in a
public issue. Open a minimal issue that describes the affected component, or
contact the repository maintainer through the private channel listed by the
project owner.

## Credential Handling

- Store API keys in environment variables, not in source files.
- Use `.env.example` as a template only.
- Do not commit `.env`, local outputs with private data, or downloaded private
  datasets.
- Treat generated reports as public unless you intentionally keep them outside
  the repository.
