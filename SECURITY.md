# Security Policy

## Reporting a vulnerability

Please report suspected vulnerabilities privately through GitHub's
[Security Advisories](https://github.com/dipuSuthar/gitops-portfolio-project/security/advisories/new)
for this repository. Do not open a public issue containing exploit details.

Include the affected component, impact, and steps to reproduce. The maintainers
will acknowledge reports as soon as practical and coordinate a fix and disclosure
with the reporter.

## Secrets and deployment configuration

Never commit credentials, private keys, or populated environment files. Configure
Docker Hub and promotion credentials as GitHub Actions secrets, and provide SMTP
and Grafana administrator credentials through Kubernetes Secrets created outside
this repository.
