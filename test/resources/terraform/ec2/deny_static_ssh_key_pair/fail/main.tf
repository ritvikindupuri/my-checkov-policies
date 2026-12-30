# Fails: EC2 instance with static SSH key pair attached
resource "aws_instance" "fail_static_key" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  key_name      = "legacy-prod-bastion-key"
}

# Fails: launch template attaching static SSH key pair to ASG/EKS nodes
resource "aws_launch_template" "fail_lt_static_key" {
  name_prefix   = "noncompliant-lt-key-"
  image_id      = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  key_name      = "eks-worker-ssh-key"
}

# Fails: spot instance request with static SSH key pair
resource "aws_spot_instance_request" "fail_spot_static_key" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  key_name      = "legacy-prod-spot-key"
}

# Fails: launch configuration with static SSH key pair
resource "aws_launch_configuration" "fail_lc_static_key" {
  name_prefix   = "noncompliant-lc-key-"
  image_id      = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  key_name      = "legacy-prod-lc-key"
}
