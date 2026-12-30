# Fails: missing root_block_device block (defaults to unencrypted or account default without explicit CMK)
resource "aws_instance" "fail_missing_root_block" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
}

# Fails: encrypted = true using AWS-managed aws/ebs key instead of customer managed KMS key
resource "aws_instance" "fail_aws_managed_key" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted = true
  }
}

# Fails: explicitly unencrypted root volume
resource "aws_instance" "fail_unencrypted" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted = false
  }
}

# Fails: encrypted = true with empty kms_key_id
resource "aws_instance" "fail_empty_key" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted  = true
    kms_key_id = ""
  }
}

# Fails: uses AWS-managed alias/aws/ebs key instead of a customer managed KMS key
resource "aws_instance" "fail_aws_managed_alias" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted  = true
    kms_key_id = "arn:aws:kms:us-east-1:123456789012:alias/aws/ebs"
  }
}

# Fails: bare KMS key ID (non-ARN form rejected by design; must use full key ARN)
resource "aws_instance" "fail_bare_key_id" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted  = true
    kms_key_id = "12345678-1234-1234-1234-123456789012"
  }
}

# Fails: bare KMS alias (non-ARN form rejected by design; must use full key ARN)
resource "aws_instance" "fail_bare_alias" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted  = true
    kms_key_id = "alias/my-cmk"
  }
}

# Fails: spot instance request with unencrypted root volume
resource "aws_spot_instance_request" "fail_spot_unencrypted" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted = false
  }
}

# Fails: valid CMK ARN provided while encrypted = false
resource "aws_instance" "fail_unencrypted_with_key" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted  = false
    kms_key_id = "arn:aws:kms:us-east-1:123456789012:key/12345678-1234-1234-1234-123456789012"
  }
}

# Fails: GovCloud AWS-managed alias/aws/ebs ARN must still be rejected
resource "aws_instance" "fail_govcloud_aws_managed_alias" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    encrypted  = true
    kms_key_id = "arn:aws-us-gov:kms:us-gov-west-1:123456789012:alias/aws/ebs"
  }
}
