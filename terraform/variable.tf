variable "function_name" {
  description = "Name for the Lambda function."
  type        = string
  default     = "vpn-session-webhook"
}

variable "telegram_bot_token" {
  description = "Telegram bot token. Provide it with TF_VAR_telegram_bot_token."
  type        = string
  sensitive   = true
}

variable "telegram_chat_id" {
  description = "Telegram chat ID. Provide it with TF_VAR_telegram_chat_id."
  type        = string
  sensitive   = true
}