# Future Features


_________ FEATURE BETTER SYNC WITH TABLEAU STATE___________
## High Level Flow
1. ✅ Add MAPPING_ID to MAPPING table to uniquely identify each mapping
2. Create SUBSCRIPTION_MAPPINGS table to track which subscriptions were created from which mappings
3. Modify subscribe_group Lambda to:
   - Check for existing subscriptions before creating new ones
   - Save subscription details after creation
   - Handle cleanup of invalid subscriptions
4. Add basic tests for new functionality

## Database Changes
- [x] Update MAPPING table
  - Add MAPPING_ID column
  - Update table definition in subscroobtion.md

- [ ] Create subscription tracking table
  ```sql
  CREATE TABLE SUBSCRIPTION_MAPPINGS (
      SUBSCRIPTION_ID VARCHAR,  -- Tableau's subscription ID
      MAPPING_ID VARCHAR,       -- Reference to the MAPPING table record
      USER_ID VARCHAR,          -- Tableau user ID
      CREATED_AT TIMESTAMP      -- When subscription was created
  );
  ```
  - Add table definition to subscroobtion.md

## Lambda Function Changes (anr_subscroobtion_subscribe_group)
- [ ] Handle existing subscriptions
  - Before creating new subscription:
    1. Check SUBSCRIPTION_MAPPINGS for existing subscription
    2. If exists:
       - Verify subscription still exists in Tableau
       - If exists in Tableau: skip or update as needed
    3. If not in SUBSCRIPTION_MAPPINGS:
       - Check Tableau directly for subscription
       - If found in Tableau: add to SUBSCRIPTION_MAPPINGS
       - If not found: create new subscription

- [ ] Add cleanup process
  - Remove subscriptions when users leave groups
  - Remove subscriptions that no longer exist in Tableau
  - Clean up orphaned records in SUBSCRIPTION_MAPPINGS

## Documentation
- [x] Update subscroobtion.md
  - Add new table definitions
  - Document subscription tracking process
  - Document cleanup process
  - Update architecture diagram if needed




________ FEATURE MULTI SITE SUPPORT ____________
## Multi-Site Support
- [x] Update subscribe_group Lambda to use `SITE_ID` from the MAPPING table for all Tableau API calls and lookups.
    - When fetching users, views, schedules, etc., always use the correct `SITE_ID`.
    - Ensure authentication/session logic supports multiple sites.
- [x] Update all queries and data models in the Lambda to pass `SITE_ID` where needed.
- [x] Add/Update tests to cover scenarios with multiple sites.
- [x] Group mappings by site_id and process each site separately with proper authentication.

**Completed:** Multi-site support has been implemented with proper site-specific authentication and processing.

________ ERROR NOTIFICATION ________________________
## Error Notification Using SQS
- [ ] Create an SQS Queue in main.tf
   - Set up a new SQS queue in AWS to handle error notifications.
- [ ] Modify the Lambda Function
  - Update the `create_subscription` function to send a message to the SQS queue when a subscription creation fails.
  - Include relevant details in the message (e.g., user ID, view ID, error message, timestamp).
- [ ] Set Up a Consumer for the SQS Queue
  - Create a separate Lambda function or service to listen to the SQS queue and handle notifications.
- [ ] Define Notification Logic
  - Determine how to notify the appropriate person (e.g., email, Slack).
- [ ] Testing
  - Test the entire flow to ensure error notifications are sent correctly.

When a subscription create fails notify ( FInd out the right person )
this needs more discovery.

_________WORKBOOK SUPPORT___________
## Add support for workbook subscriptions
- [ ] Add a toggle to the front-end to allow for workbook or view subscriptions
- [ ] Update the `content_type` column handling in the `insert_to_mapping_table` query in Retool 
