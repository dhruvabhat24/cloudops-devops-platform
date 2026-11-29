# Security Policy

## CloudOps — AWS Serverless Incident Management Platform

Security is an important part of the CloudOps project.

This project demonstrates AWS security best practices,
least-privilege access control, secure CI/CD deployment,
and responsible vulnerability disclosure.

## Supported Versions

This is a personal DevOps portfolio project.

| Version | Supported |
|---------|-----------|
| Latest main branch | Yes |
| Older commits | No |

Security improvements are applied to the latest
version of the project.

## Reporting a Vulnerability

If you discover a security vulnerability, please
report it privately.

Do not disclose sensitive vulnerabilities through
public GitHub issues, pull requests, or discussions.

### Preferred Reporting Method

Use GitHub's private vulnerability reporting feature,
if enabled for this repository.

Repository:
https://github.com/dhruvabhat24/cloudops-devops-platform

Navigate to:

Security → Advisories → Report a vulnerability

If private vulnerability reporting is unavailable,
open a GitHub issue requesting a private reporting
channel without including vulnerability details.

### Response Expectations

This is an independently maintained learning project.

Security reports will be reviewed on a best-effort
basis. No formal response or remediation SLA is
guaranteed.

## Security Architecture

The project uses the following AWS services:

- AWS IAM
- AWS Lambda
- Amazon DynamoDB
- Amazon API Gateway
- Amazon CloudWatch
- AWS STS

GitHub Actions is used for CI/CD automation.

## Identity and Access Management

AWS IAM follows the principle of least privilege.

Separate IAM roles are used for application execution
and GitHub Actions deployment.

### Lambda Execution Role

Role:

cloudops-lambda-execution-role

The role permits the Lambda function to:

- Write application logs to CloudWatch
- Read incident records from DynamoDB
- Create incident records
- Update existing incident records
- List incidents through permitted table operations

DynamoDB permissions are scoped to the intended
cloudops-incidents table.

### GitHub Deployment Role

Role:

cloudops-github-deploy-role

The role permits GitHub Actions to:

- Inspect the existing Lambda function
- Read Lambda configuration
- Update Lambda application code

The role does not grant broad AWS administrative access.

## GitHub OIDC Authentication

GitHub Actions authenticates to AWS using OpenID
Connect (OIDC) and AWS Security Token Service (STS).

This avoids storing long-lived AWS access keys
inside the GitHub repository.

The IAM trust relationship restricts access to
the intended GitHub repository and approved
workflow contexts.

The deployment workflow uses temporary AWS credentials.

## CI/CD Security

The GitHub Actions deployment workflow includes:

- Manual deployment initiation
- Explicit deployment confirmation
- Main-branch restrictions
- Python automated testing
- CloudFormation static validation
- Deployment package integrity checks
- GitHub environment approval
- OIDC authentication
- Least-privilege AWS permissions
- Lambda deployment status verification
- Post-deployment health checks

Deployment targets only the existing Lambda function:

cloudops-health-check

The pipeline does not create additional DynamoDB
tables or API Gateway resources.

## Application Security

The incident management application runs on AWS Lambda.

The application uses the DynamoDB partition key:

incidentID

The public API Gateway currently exposes only:

GET /health

Incident creation and modification operations are
not publicly exposed through API Gateway.

API Gateway throttling is configured to reduce
uncontrolled request rates.

## Secrets Management

The following must never be committed to GitHub:

- AWS access keys
- AWS secret access keys
- AWS session tokens
- GitHub personal access tokens
- Passwords
- OIDC JWT tokens
- Private environment files containing credentials
- Sensitive application data

The .gitignore file excludes common local
development and environment files.

If a credential is accidentally exposed, it should
be revoked or rotated immediately.

Removing a credential from the latest commit alone
does not remove it from Git history.

## Infrastructure Security

The CloudFormation template describes the intended
AWS infrastructure.

It is validated using cfn-lint.

The existing AWS resources were created manually
and have not been imported into CloudFormation.

Infrastructure changes require separate review
before deployment.

## Monitoring and Logging

Amazon CloudWatch is used to inspect:

- Lambda invocations
- Execution errors
- Execution duration
- Throttling
- Application execution logs

Logs should not contain passwords, access tokens,
or other sensitive credentials.

## Backup and Recovery

A known-good Lambda deployment ZIP is stored
outside the public GitHub repository.

The backup has a recorded SHA-256 checksum.

The recovery procedure is documented in:

docs/ROLLBACK.md

The rollback procedure has not yet been tested
end to end.

## Security Limitations

This project is intended for learning and
portfolio demonstration.

It is not represented as a production-certified
security implementation.

Current limitations include:

- No independent security audit
- No automated vulnerability remediation
- No public incident write endpoints
- No automated rollback mechanism
- No end-to-end rollback test
- No automated CloudWatch security alerting

## Responsible Disclosure

Please avoid:

- Accessing AWS resources without authorization
- Attempting to retrieve credentials
- Modifying or deleting incident records
- Performing denial-of-service testing
- Publishing sensitive vulnerability details

Only authorized testing against resources you own
or have explicit permission to test is permitted.

## Security Maintenance

Security improvements may include:

- Dependency vulnerability scanning
- GitHub Dependabot
- GitHub CodeQL
- Additional automated security testing
- Stronger deployment approval controls
- Improved logging and incident response

These improvements will be evaluated based on
project requirements and available free services.

## Maintainer

GitHub:
https://github.com/dhruvabhat24

Project:
https://github.com/dhruvabhat24/cloudops-devops-platform
