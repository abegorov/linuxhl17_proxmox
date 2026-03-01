variable "project" {
  type        = string
  description = "Project name"
}
variable "endpoint" {
  type        = string
  description = "The endpoint for the Proxmox Virtual Environment API"
}
variable "username" {
  type        = string
  description = "The username and realm for the Proxmox Virtual Environment API"
}
variable "password_file" {
  type        = string
  description = "The file with the password for the Proxmox Virtual Environment API"
}
variable "insecure" {
  type        = bool
  description = "Whether to skip the TLS verification step"
}
variable "datastore_id" {
  type        = string
  description = "The identifier for the datastore to create the disk in"
}
