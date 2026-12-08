# Fails: uses mutable :latest tag
resource "aws_ecs_task_definition" "fail_latest_tag" {
  family = "noncompliant-latest"

  container_definitions = jsonencode([
    {
      name  = "app"
      image = "123456789012.dkr.ecr.us-east-1.amazonaws.com/app:latest"
    }
  ])
}

# Fails: uses mutable version tag without SHA256 digest
resource "aws_ecs_task_definition" "fail_mutable_version_tag" {
  family = "noncompliant-version-tag"

  container_definitions = jsonencode([
    {
      name  = "app"
      image = "123456789012.dkr.ecr.us-east-1.amazonaws.com/app:v1.4.2"
    }
  ])
}

# Fails: multi-container definition where one container pins digest and sidecar uses mutable tag
resource "aws_ecs_task_definition" "fail_mixed_containers" {
  family = "noncompliant-mixed"

  container_definitions = jsonencode([
    {
      name  = "app"
      image = "123456789012.dkr.ecr.us-east-1.amazonaws.com/app@sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
    },
    {
      name  = "sidecar"
      image = "fluent/fluent-bit:latest"
    }
  ])
}
