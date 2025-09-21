terraform {
  backend "http" {
    address        = "YOUR_TERRAFORM_STATE_URL"
    lock_address   = "YOUR_TERRAFORM_LOCK_URL"
    unlock_address = "YOUR_TERRAFORM_UNLOCK_URL"
    lock_method    = "POST"
    unlock_method  = "DELETE"
    retry_wait_min = 5
  }
}

provider "aws" {
  region = "us-west-2"
}

resource "aws_iam_role" "subscription_lambda_role" {
  name = "subscription_lambda_execution_role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Action = "sts:AssumeRole",
      Effect = "Allow",
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
}

resource "aws_iam_role_policy" "subscription_lambda_combined_policy" {
  name = "subscription_lambda_combined_policy"
  role = aws_iam_role.subscription_lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect = "Allow",
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ],
        Resource = "*"
      },
      {
        Effect = "Allow",
        Action = [
          "secretsmanager:GetSecretValue",
          "secretsmanager:DescribeSecret"
        ],
        Resource = "*"
      }
    ]
  })
}

resource "aws_lambda_function" "subscription_pull_data" {
  function_name = "subscription_pull_data"
  role          = aws_iam_role.subscription_lambda_role.arn
  runtime       = "python3.12"
  handler       = "lambda_function.lambda_handler"
  filename      = "pull_data_function.zip"
  source_code_hash = filebase64sha256("pull_data_function.zip")
  timeout       = 300
  memory_size   = 128
  layers        = ["YOUR_SNOWFLAKE_LAMBDA_LAYER_ARN"]
}

resource "aws_lambda_function" "subscription_subscribe_group" {
  function_name = "subscription_subscribe_group"
  role          = aws_iam_role.subscription_lambda_role.arn
  runtime       = "python3.12"
  handler       = "lambda_function.lambda_handler"
  filename      = "subscribe_group_function.zip"
  source_code_hash = filebase64sha256("subscribe_group_function.zip")
  timeout       = 300
  memory_size   = 128
  layers        = ["YOUR_SNOWFLAKE_LAMBDA_LAYER_ARN"]
}

resource "aws_cloudwatch_event_rule" "daily_trigger" {
  name                = "daily_trigger"
  description         = "Trigger both Lambda functions once per day"
  schedule_expression = "cron(0 13 * * ? *)"
}

resource "aws_cloudwatch_event_target" "pull_data_target" {
  rule      = aws_cloudwatch_event_rule.daily_trigger.name
  target_id = "PullDataLambda"
  arn       = aws_lambda_function.subscription_pull_data.arn
}

resource "aws_cloudwatch_event_target" "subscribe_group_target" {
  rule      = aws_cloudwatch_event_rule.daily_trigger.name
  target_id = "SubscribeGroupLambda"
  arn       = aws_lambda_function.subscription_subscribe_group.arn
}

resource "aws_lambda_permission" "allow_eventbridge_pull_data" {
  statement_id  = "AllowExecutionFromEventBridgePullData"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.subscription_pull_data.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.daily_trigger.arn
}

resource "aws_lambda_permission" "allow_eventbridge_subscribe_group" {
  statement_id  = "AllowExecutionFromEventBridgeSubscribeGroup"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.subscription_subscribe_group.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.daily_trigger.arn
}

# Function URLs
resource "aws_lambda_function_url" "pull_data_url" {
  function_name      = aws_lambda_function.subscription_pull_data.function_name
  authorization_type = "NONE"
}

resource "aws_lambda_function_url" "subscribe_group_url" {
  function_name      = aws_lambda_function.subscription_subscribe_group.function_name
  authorization_type = "NONE"
}

# Output the Function URLs
output "pull_data_url" {
  value = aws_lambda_function_url.pull_data_url.url_id
  description = "The URL of the pull_data Lambda function"
}

output "subscribe_group_url" {
  value = aws_lambda_function_url.subscribe_group_url.url_id
  description = "The URL of the subscribe_group Lambda function"
}
