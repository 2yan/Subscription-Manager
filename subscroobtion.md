# Subscription Manager

## Project Overview
A subscription management system for Tableau reports using AWS Lambda functions and a database. The system manages group-based subscriptions to Tableau reports, ensuring users have access to the reports they need.

## Architecture
- AWS Lambda functions for subscription management
- Database for data storage and mapping
- Tableau Server API for subscription management
- AWS EventBridge for scheduling (currently disabled)

## Database Schema

### Database Tables
**All tables reside in the schema `YOUR_DATABASE.YOUR_SCHEMA`**

#### GROUPS
```sql
CREATE TABLE GROUPS (
    GROUP_ID VARCHAR,
    GROUP_NAME VARCHAR,
    SERVER VARCHAR,
    SITE_ID VARCHAR
)
```
- `GROUP_ID`: Tableau group identifier
- `GROUP_NAME`: Tableau group name
- `SERVER`: Tableau server where the group resides
- `SITE_ID`: Tableau site identifier


#### SCHEDULES
```sql
CREATE TABLE SCHEDULES (
    SCHEDULE_ID VARCHAR,
    SCHEDULE_NAME VARCHAR,
    SERVER VARCHAR,
    SITE_ID VARCHAR
)
```
- `SCHEDULE_ID`: Tableau schedule identifier
- `SCHEDULE_NAME`: Tableau schedule name
- `SERVER`: Tableau server where the schedule resides
- `SITE_ID`: Tableau site identifier

#### SITES
```sql
CREATE TABLE SITES (
    SERVER VARCHAR,
    SITE_ID VARCHAR,
    SITE_NAME VARCHAR
)
```
- `SERVER`: Tableau server where the site resides
- `SITE_ID`: Tableau site identifier
- `SITE_ID`: Tableau site name


#### SUBSCRIPTIONS
```sql
CREATE TABLE SUBSCRIPTIONS (
    SUBSCRIPTION_ID VARCHAR,
    SUBJECT VARCHAR,
    USER_ID VARCHAR,
    SCHEDULE_ID VARCHAR,
    CONTENT_ID VARCHAR,
    CONTENT_TYPE VARCHAR,
    SERVER VARCHAR,
    SITE_ID VARCHAR
)
```
- `SUBSCRIPTION_ID`: Tableau subscription identifier
- `SUBJECT`: Subject line for the subscription
- `USER_ID`: Tableau user identifier
- `SCHEDULE_ID`: Tableau schedule identifier
- `SCHEDULE_NAME`: Tableau schedule name
- `CONTENT_ID`: Tableau content identifier
- `CONTENT_TYPE`: Specifies the type of Tableau resource, i.e. "View"
- `SERVER`: Tableau server where the subscription resides
- `SITE_ID`: Tableau site identifier


#### VIEWS
```sql
CREATE TABLE VIEWS (
    VIEW_ID VARCHAR,
    VIEW_NAME VARCHAR,
    WORKBOOK_ID VARCHAR,
    CONTENT_URL VARCHAR,
    SERVER VARCHAR,
    SITE_ID VARCHAR
)
```
- `VIEW_ID`: Tableau view identifier
- `VIEW_NAME`: Tableau view name
- `WORKBOOK_ID`: Tableau workbook identifier for the view
- `CONTENT_URL`: URL for the location of the Tableau view
- `SERVER`: Tableau server where the view resides
- `SITE_ID`: Tableau site identifier


#### WORKBOOKS
```sql
CREATE TABLE WORKBOOKS (
    WORKBOOK_ID VARCHAR,
    WORKBOOK_NAME VARCHAR,
    SERVER VARCHAR,
    SITE_ID VARCHAR
)
```
- `WORKBOOK_ID`: Tableau workbook identifier
- `WORKBOOK_NAME`: Tableau workbook name
- `SERVER`: Tableau server where the workbook resides
- `SITE_ID`: Tableau site identifier


#### USERS
```sql
CREATE TABLE USERS (
    USER_ID VARCHAR,
    FULL_NAME VARCHAR,
    EMAIL VARCHAR,
    SERVER VARCHAR,
    SITE_ID VARCHAR
)
```
- `USER_ID`: Tableau user identifier
- `FULL_NAME`: Full name of the user
- `EMAIL`: Email address for the user
- `SERVER`: Tableau server where the user resides
- `SITE_ID`: Tableau site identifier


#### MAPPING
```sql
CREATE TABLE IF NOT EXISTS MAPPING (
    MAPPING_ID VARCHAR,        -- Unique identifier for the mapping
    GROUP_ID VARCHAR,          -- Tableau group identifier
    VIEW_ID VARCHAR,           -- Tableau view identifier
    SCHEDULE_ID VARCHAR,       -- Tableau schedule identifier
    SITE_ID VARCHAR,           -- Tableau site identifier
    SUBJECT VARCHAR,           -- Email subject line for the subscription
    ATTACH_IMAGE BOOLEAN,      -- Whether to attach image
    ATTACH_PDF BOOLEAN,        -- Whether to attach PDF
    PAGE_ORIENTATION VARCHAR,  -- PDF orientation (PORTRAIT/LANDSCAPE)
    PAGE_SIZE_OPTION VARCHAR,  -- PDF page size (e.g., A4)
    MESSAGE VARCHAR,           -- Custom message for subscription
    SEND_IF_VIEW_EMPTY BOOLEAN,-- Whether to send if view is empty
    CONTENT_TYPE VARCHAR       -- Type of content (e.g., "View")
);
```
- `MAPPING_ID`: Unique identifier for the mapping
- `GROUP_ID`: Tableau group identifier
- `VIEW_ID`: Tableau view identifier
- `SCHEDULE_ID`: Tableau schedule identifier
- `SITE_ID`: Tableau site identifier
- `SUBJECT`: Email subject line for the subscription
- `ATTACH_IMAGE`: Whether to attach image
- `ATTACH_PDF`: Whether to attach PDF
- `PAGE_ORIENTATION`: PDF orientation (PORTRAIT/LANDSCAPE)
- `PAGE_SIZE_OPTION`: PDF page size (e.g., A4)
- `MESSAGE`: Custom message for subscription
- `SEND_IF_VIEW_EMPTY`: Whether to send if view is empty
- `CONTENT_TYPE`: Type of content (e.g., "View")

### PAYLOAD_CONFIGURATIONS
```sql
CREATE TABLE PAYLOAD_CONFIGURATIONS (
    COLUMN_NAME STRING,       -- The name of the configurable payload field
    ALLOWED_VALUE STRING      -- A valid value for the corresponding field
);
```

## Components

### Lambda Functions

#### subscription_subscribe_group
- Purpose: Manages group-based subscriptions
- Runtime: Python 3.12
- Memory: 128MB
- Timeout: 30 seconds
- Dependencies:
  - boto3
  - requests
  - snowflake-connector-python
  - cryptography

#### subscription_pull_data
- Purpose: Pulls data from Tableau
- Runtime: Python 3.12
- Memory: 128MB
- Timeout: 300 seconds
- Dependencies: Same as subscribe_group

## AWS Resources
- Lambda Functions
- IAM Roles and Policies
- CloudWatch Event Rules (currently disabled)
- Secrets Manager (for credentials)

## Tableau Integration
- Uses Tableau Server API v3.23
- Manages subscriptions through API endpoints
- Handles authentication via Secrets Manager

## Security
- Credentials stored in AWS Secrets Manager
- IAM roles with least privilege
- Secure API communication

## Deployment
- Terraform for infrastructure
- GitLab CI/CD for deployment
- State management via GitLab

## Future Features
See TODO.md for planned features and improvements.

## Recent Changes
- Added subscription management functionality
- Implemented group-based subscription creation
- Added Snowflake integration for mappings
- Added Tableau API integration
- Added comprehensive testing
- Updated pull_data lambda timeout to 300 seconds
- Added SUBJECT column to MAPPING table
- Temporarily disabled daily triggers

## Testing
- Unit tests for Lambda functions
- Integration tests for Tableau API
- Snowflake connection tests

## Dependencies
- AWS Lambda Layer: YOUR_SNOWFLAKE_LAYER
- Python packages in requirements.txt
- Terraform for infrastructure 