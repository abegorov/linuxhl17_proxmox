provider "proxmox" {
  endpoint  = var.endpoint
  username  = var.username
  password  = split(" ", file(var.password_file))[0]
  insecure  = var.insecure
}
