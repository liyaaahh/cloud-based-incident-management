# Cloud-Based Incident Management and Real-Time Operations Monitoring Platform

## Project Overview

This project is a cloud-based incident management platform developed using Python, Streamlit and Amazon Web Services (AWS).

It allows users to report incidents, track their status, upload supporting attachments and monitor operational activities through an interactive dashboard.

## Features

- User login with Administrator and Reporter roles.
- Incident reporting with title, description, category and severity.
- Unique incident identification.
- Incident search and filtering.
- Incident status tracking.
- Attachment uploads using Amazon S3.
- Persistent incident storage using Amazon DynamoDB.
- AWS Lambda-based incident processing.
- CloudWatch logging for monitoring Lambda execution.
- Dashboard displaying incident statistics, severity distribution, category distribution and daily trends.
- Average resolution time calculation for incidents with recorded resolution timestamps.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface and dashboard |
| Amazon DynamoDB | Incident data storage |
| Amazon S3 | Attachment storage |
| AWS Lambda | Serverless incident processing |
| Amazon CloudWatch | Execution logs and monitoring |
| Boto3 | Python integration with AWS |
| GitHub | Version control and project hosting |

## Project Architecture

1. Users interact with the Streamlit application.
2. Incident information is stored in Amazon DynamoDB.
3. Optional attachments are uploaded to Amazon S3.
4. The application invokes an AWS Lambda function when a new incident is submitted.
5. Lambda execution logs are recorded in Amazon CloudWatch.
6. The dashboard retrieves incident information and displays operational statistics.

## Installation and Setup

### Prerequisites

- Python 3
- AWS account
- AWS CLI
- Git

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure AWS credentials

Configure AWS credentials locally using:

```bash
aws configure
```

Set the AWS region to:

```text
ap-south-1
```

Do not upload AWS access keys or secret keys to GitHub.

### Configure application secrets

Create a `.streamlit` folder in the project directory and add a `secrets.toml` file containing the demo login credentials.

Do not upload this file to GitHub.

### Run the application

```bash
streamlit run app.py
```

## Security Notes

- AWS credentials are configured locally and are not stored in the source code.
- The S3 bucket is configured as private.
- Application login and role-based interface restrictions are implemented for demonstration purposes.
- Production deployment would require stronger authentication and server-side authorization.

## Future Enhancements

- Integration with Amazon Cognito for secure authentication.
- Fine-grained AWS permissions for different user roles.
- Automated incident notifications.
- CloudWatch alarms and alerting.
- Automated testing and CI/CD integration.

## Author

Developed as an internship project.
