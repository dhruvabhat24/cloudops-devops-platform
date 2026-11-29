# CloudOps — AWS Serverless Incident Management Platform

![Python](https://img.shields.io/badge/Python-3.13-blue)
![AWS](https://img.shields.io/badge/AWS-Serverless-orange)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-blue)
![CloudFormation](https://img.shields.io/badge/IaC-CloudFormation-green)

## Project Overview

CloudOps is an AWS serverless incident management platform built
using Python, AWS Lambda, Amazon DynamoDB, and API Gateway.

The project demonstrates practical DevOps engineering skills,
including:

- AWS serverless application development
- IAM least-privilege access control
- Infrastructure as Code (IaC)
- Automated Python testing
- Continuous Integration and Continuous Deployment
- GitHub Actions and AWS OIDC authentication
- CloudWatch monitoring and troubleshooting
- Deployment approval and rollback preparation

The project was developed using AWS Management Console,
VS Code, Git, GitHub, and GitHub Actions.

No local AWS CLI or SAM CLI installation was required.

---

## Architecture

### Application Architecture

```text
             HTTPS Client
                  |
                  v
          Amazon API Gateway
              GET /health
                  |
                  v
              AWS Lambda
          cloudops-health-check
                  |
                  v
            Amazon DynamoDB
           cloudops-incidents
                  |
                  v
            Incident Records
          Partition Key: incidentID

             Amazon CloudWatch
              Logs + Metrics
```

### CI/CD Architecture

```text
             Developer
                 |
                 v
          GitHub Repository
                 |
                 v
          GitHub Actions CI
                 |
          +------+------+
          |             |
          v             v
       pytest        cfn-lint
          |             |
          +------+------+
                 |
                 v
          Lambda ZIP Package
                 |
                 v
         Manual DEPLOY Trigger
                 |
                 v
       GitHub Environment Approval
                 |
                 v
         GitHub OIDC Authentication
                 |
                 v
           AWS STS Temporary
              Credentials
                 |
                 v
        Existing AWS Lambda Update
                 |
                 v
          Deployment Verification
                 |
                 v
          HTTPS Health Check
```

---

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python 3.13 | Application development |
| AWS Lambda | Serverless compute |
| Amazon DynamoDB | Incident data storage |
| Amazon API Gateway | HTTPS API endpoint |
| AWS IAM | Identity and access management |
| AWS CloudFormation | Infrastructure as Code |
| Git | Source version control |
| GitHub | Repository hosting |
| GitHub Actions | CI/CD automation |
| GitHub OIDC | Secure AWS authentication |
| pytest | Automated unit testing |
| cfn-lint | CloudFormation validation |
| Amazon CloudWatch | Monitoring and logging |
| VS Code | Local development |

---

## AWS Resources

### AWS Lambda

Function name:

`cloudops-health-check`

Configuration:

- Runtime: Python 3.13
- Handler: lambda_function.lambda_handler
- Memory: 128 MB
- Timeout: 10 seconds
- Region: ap-south-1

The Lambda function implements the incident management
application and interacts with DynamoDB.

### Amazon DynamoDB

Table name:

`cloudops-incidents`

Partition key:

`incidentID`

Partition key type:

`String`

The DynamoDB table stores incident records containing
information such as:

- Incident ID
- Title
- Severity
- Status

### Amazon API Gateway

HTTP API:

`cloudops-http-api`

Public route:

`GET /health`

Example response:

```json
{
  "status": "healthy",
  "service": "cloudops-api"
}
```

Only the health-check endpoint is publicly exposed.

Incident creation, retrieval, listing, and updates were
tested through direct Lambda invocations.

---

## Application Features

The application supports the following operations:

| Method | Route | Description |
|--------|-------|-------------|
| GET | /health | Application health check |
| GET | /incidents | List incidents |
| GET | /incidents/{incidentID} | Retrieve an incident |
| POST | /incidents | Create an incident |
| PATCH | /incidents/{incidentID} | Update incident status |

The incident routes are implemented in Lambda but are not
publicly exposed through API Gateway.

Supported incident statuses include:

- OPEN
- IN_PROGRESS
- RESOLVED

DynamoDB operations use the exact partition key `incidentID`.

---

## Project Structure

```text
cloudops-devops-platform/
|
|-- .github/
|   |-- workflows/
|       |-- ci.yml
|       |-- deploy.yml
|       |-- oidc-test.yml
|
|-- docs/
|   |-- ROLLBACK.md
|
|-- infrastructure/
|   |-- template.yaml
|
|-- src/
|   |-- app.py
|
|-- tests/
|   |-- test_app.py
|
|-- requirements.txt
|-- requirements-dev.txt
|-- .gitignore
|-- README.md
```

---

## Infrastructure as Code

AWS CloudFormation is used to describe the intended
infrastructure configuration.

The template is located at:

`infrastructure/template.yaml`

It defines:

- DynamoDB table
- Lambda execution role
- Lambda function
- API Gateway HTTP API
- Lambda integration
- GET /health route
- API Gateway stage and throttling
- Lambda invocation permissions

### Validate CloudFormation

```bash
cfn-lint infrastructure/template.yaml
```

The template passed cfn-lint validation.

Important:

The AWS resources were originally created manually.

The CloudFormation template has not been deployed or used
to import the existing resources into a stack.

---

## Automated Python Testing

pytest is used for application testing.

### Run tests locally

```bash
python -m pytest -v
```

Test results:

```text
12 passed
```

The tests cover incident API behavior and validation
using mocked or fake DynamoDB interactions.

A deliberate failing test was introduced in a temporary
Git branch to verify that GitHub Actions correctly
detects application failures.

The temporary branch was removed after testing.

---

## Continuous Integration

The GitHub Actions CI workflow is defined in:

`.github/workflows/ci.yml`

CI automatically runs when code is pushed to main
or when a pull request targets main.

Pipeline stages:

1. Checkout source code
2. Configure Python 3.13
3. Install dependencies
4. Run pytest
5. Validate CloudFormation with cfn-lint

A successful CI run confirms that automated tests
and static infrastructure validation have passed.

---

## Continuous Deployment

The deployment workflow is defined in:

`.github/workflows/deploy.yml`

The workflow deploys updated application code to the
existing AWS Lambda function.

### Deployment Process

1. Manually trigger GitHub Actions deployment
2. Select the main branch
3. Enter DEPLOY confirmation
4. Run Python tests
5. Validate CloudFormation
6. Package Lambda source code
7. Verify ZIP integrity and SHA-256
8. Upload the deployment artifact
9. Request GitHub environment approval
10. Authenticate to AWS through OIDC
11. Verify existing Lambda configuration
12. Update existing Lambda code
13. Wait for successful deployment
14. Verify deployed code SHA-256
15. Test the HTTPS health endpoint

The CI/CD deployment pipeline completed successfully.

### Deployment Security

The deployment uses:

- GitHub OIDC
- AWS STS temporary credentials
- Repository-specific IAM trust conditions
- Main-branch restrictions
- GitHub environment approval
- Least-privilege Lambda permissions

No permanent AWS access keys are stored in GitHub.

The deployment role is restricted to:

- lambda:GetFunction
- lambda:GetFunctionConfiguration
- lambda:UpdateFunctionCode

The deployment updates the existing Lambda function only.

---

## IAM Security

Two IAM roles are used for separate responsibilities.

### Lambda Execution Role

`cloudops-lambda-execution-role`

Permissions include:

- CloudWatch logging
- DynamoDB GetItem
- DynamoDB PutItem
- DynamoDB Scan
- DynamoDB UpdateItem

### GitHub Deployment Role

`cloudops-github-deploy-role`

GitHub Actions assumes this role using OIDC.

Its permissions are restricted to inspecting and
updating the existing Lambda function code.

The IAM trust policy restricts role assumption to
the intended GitHub repository and approved workflow
contexts.

---

## Monitoring and Logging

Amazon CloudWatch is used for operational monitoring.

The Lambda monitoring dashboard provides:

- Invocations
- Errors
- Duration
- Throttles
- Concurrent executions

The Lambda log group is:

`/aws/lambda/cloudops-health-check`

CloudWatch execution logs were verified.

Log entries include:

```text
START RequestId: ...
END RequestId: ...
REPORT RequestId: ...
```

These logs help investigate execution failures,
duration, and memory usage.

---

## Rollback and Recovery

A known-good Lambda deployment ZIP was downloaded
from the existing AWS Lambda function.

Backup filename:

`cloudops-health-check-known-good.zip`

The backup is stored locally outside the public
GitHub repository.

A SHA-256 hash was generated and recorded to verify
the backup's integrity.

### Recovery Procedure

1. Pause further deployments
2. Open AWS Lambda Console
3. Select cloudops-health-check
4. Upload the known-good ZIP
5. Wait for the Lambda update to finish
6. Test GET /health
7. Inspect CloudWatch logs
8. Confirm existing DynamoDB records remain accessible

The recovery procedure is documented in:

`docs/ROLLBACK.md`

Note:

The rollback procedure has been prepared but has
not been tested end to end.

---

## Cost Optimization

The project was designed to minimize AWS usage.

Cost precautions include:

- Existing AWS resources reused
- Lambda configured with 128 MB memory
- API Gateway throttling configured
- DynamoDB provisioned capacity kept minimal
- No unnecessary CloudFormation deployments
- No additional paid monitoring dashboards
- No unnecessary AWS services

AWS usage is subject to service pricing,
Free Tier eligibility, and account limits.

Promotional credits do not guarantee zero charges.

---

## Key DevOps Learnings

This project provided hands-on experience with:

1. Creating and securing AWS IAM identities
2. Writing least-privilege IAM JSON policies
3. Building Python AWS Lambda applications
4. Integrating Lambda with DynamoDB
5. Testing APIs through AWS Lambda Console
6. Configuring API Gateway integrations
7. Writing CloudFormation YAML
8. Validating infrastructure using cfn-lint
9. Managing source code with Git and GitHub
10. Creating automated CI pipelines
11. Detecting failing tests in CI
12. Configuring GitHub OIDC authentication
13. Troubleshooting AWS STS AccessDenied errors
14. Implementing approval-controlled deployments
15. Verifying Lambda deployment integrity
16. Inspecting CloudWatch metrics and logs
17. Preparing rollback and recovery procedures

---

## Current Limitations

The project intentionally has the following limitations:

- CloudFormation does not manage the existing resources.
- Only GET /health is publicly exposed.
- Incident CRUD operations are tested through Lambda.
- Deployment requires manual initiation and approval.
- Rollback has not been tested end to end.
- No automated CloudWatch alarms are configured.

These are potential areas for future improvement.

---

## Project Status

- AWS serverless application: Completed
- DynamoDB integration: Completed
- API Gateway health check: Completed
- Python automated tests: Completed
- CloudFormation validation: Completed
- GitHub Actions CI: Completed
- GitHub OIDC authentication: Completed
- GitHub Actions CD: Completed
- CloudWatch monitoring: Verified
- Rollback documentation: Prepared

## Author

GitHub: [dhruvabhat24](https://github.com/dhruvabhat24)

Repository:
[cloudops-devops-platform](https://github.com/dhruvabhat24/cloudops-devops-platform)