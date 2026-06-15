terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
}
provider "aws" { region = var.aws_region }

resource "aws_vpc" "main" {
  cidr_block = "10.0.0.0/16"
  tags = { Name = "mark42-vpc-${var.env}" }
}
resource "aws_subnet" "public" {
  vpc_id = aws_vpc.main.id
  cidr_block = "10.0.1.0/24"
  map_public_ip_on_launch = true
}

resource "aws_instance" "app" {
  ami = "ami-0dee22c13ea7a9a67"
  instance_type = var.env == "prod" ? "g4dn.xlarge" : "t2.large" # GPU for prod
  subnet_id = aws_subnet.public.id
  tags = { Name = "mark42-ec2-${var.env}" }
}
