# Fails in HCL scan: encryption_config specifies resources = ["secrets"] with no provider block.
# Kept separate from fail/ because hashicorp/aws rejects missing provider blocks during terraform plan.
resource "aws_eks_cluster" "fail_missing_provider_block" {
  name     = "fail-missing-provider-block"
  role_arn = "arn:aws:iam::123456789012:role/eks-role"

  encryption_config {
    resources = ["secrets"]
  }

  vpc_config {
    subnet_ids = [
      "subnet-12345678",
      "subnet-87654321"
    ]
  }
}
