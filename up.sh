#!/bin/sh
set -eu
vagrant up
terraform init -input=false
terraform apply -input=false -auto-approve
