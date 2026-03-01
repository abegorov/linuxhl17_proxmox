resource "proxmox_virtual_environment_vm" "vm" {
  name        = format("%s-vm-%02d", var.project, 1)
  description = "Managed by Terraform"
  tags        = ["terraform"]

  node_name   = format("%s-%02d", var.project, 1)

  bios        = "ovmf"
  efi_disk {
    datastore_id = var.datastore_id
  }
  cpu {
    cores   = 1
  }
  memory {
    dedicated = 512
  }
  disk {
    datastore_id = var.datastore_id
    interface    = "scsi0"
    size         = 1
  }
  network_device {
    bridge = "vmbr0"
  }
}
