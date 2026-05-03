resource "aws_dynamodb_table" "url_table" {
  name         = "url-shortener-urls"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "code"

  attribute {
    name = "code"
    type = "S"
  }

  tags = {
    Name        = "url-shortener-urls"
    Environment = var.environment
    Project     = var.project_name
  }
}