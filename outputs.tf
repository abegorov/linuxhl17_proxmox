output "vm_id" {
  description = "The VM identifier"
  value = proxmox_virtual_environment_vm.vm.vm_id
}
output "vm_name" {
  description = "The VM name"
  value = proxmox_virtual_environment_vm.vm.name
}
output "vm_node_name" {
  description = "The VM name node name"
  value = proxmox_virtual_environment_vm.vm.node_name
}
