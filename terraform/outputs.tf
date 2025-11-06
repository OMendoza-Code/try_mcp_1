output "api_gateway_url" {
  description = "API Gateway URL for the chat endpoint"
  value       = "https://${aws_api_gateway_rest_api.chat_api.id}.execute-api.${var.aws_region}.amazonaws.com/prod/chat"
}

output "s3_website_url" {
  description = "S3 static website URL"
  value       = "http://${aws_s3_bucket.frontend_bucket.id}.s3-website-${var.aws_region}.amazonaws.com"
}

output "s3_bucket_name" {
  description = "S3 bucket name for frontend hosting"
  value       = aws_s3_bucket.frontend_bucket.id
}

output "lambda_function_name" {
  description = "Lambda function name"
  value       = aws_lambda_function.chat_function.function_name
}

output "lambda_function_arn" {
  description = "Lambda function ARN"
  value       = aws_lambda_function.chat_function.arn
}

output "api_gateway_id" {
  description = "API Gateway REST API ID"
  value       = aws_api_gateway_rest_api.chat_api.id
}