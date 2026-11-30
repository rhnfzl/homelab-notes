terraform {
  required_version = ">= 1.7.0"
  required_providers {
    proxmox = {
      source  = "bpg/proxmox"
      version = "0.101.1"
    }
  }
}

resource "proxmox_virtual_environment_container" "fixture" {
  node_name    = "example-node"
  started      = false
  unprivileged = true

  initialization {
    hostname = "example-service"
  }

  operating_system {
    template_file_id = "example-storage:vztmpl/example-linux.tar.zst"
    type             = "debian"
  }

  disk {
    datastore_id = "example-storage"
    size         = 8
  }

  cpu {
    cores = 1
  }

  memory {
    dedicated = 512
  }
}
