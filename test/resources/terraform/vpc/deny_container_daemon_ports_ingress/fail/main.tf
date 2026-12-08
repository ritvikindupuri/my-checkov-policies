# Fails: unencrypted Docker daemon API exposed to 0.0.0.0/0
resource "aws_vpc_security_group_ingress_rule" "fail_docker_2375" {
  security_group_id = "sg-0123456789abcdef0"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 2375
  to_port           = 2375
  ip_protocol       = "tcp"
}

# Fails: Kubernetes Kubelet API exposed over IPv6 ::/0
resource "aws_vpc_security_group_ingress_rule" "fail_ipv6_kubelet_10250" {
  security_group_id = "sg-0123456789abcdef0"
  cidr_ipv6         = "::/0"
  from_port         = 10250
  to_port           = 10250
  ip_protocol       = "tcp"
}

# Fails: broad port range overlapping Kubernetes API server 6443
resource "aws_vpc_security_group_ingress_rule" "fail_range_overlapping_6443" {
  security_group_id = "sg-0123456789abcdef0"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 6000
  to_port           = 7000
  ip_protocol       = "tcp"
}

# Fails: etcd cluster ports 2379-2380 exposed to 0.0.0.0/0 via aws_security_group_rule
resource "aws_security_group_rule" "fail_sgr_etcd" {
  security_group_id = "sg-0123456789abcdef0"
  type              = "ingress"
  cidr_blocks       = ["0.0.0.0/0"]
  from_port         = 2379
  to_port           = 2380
  protocol          = "tcp"
}
