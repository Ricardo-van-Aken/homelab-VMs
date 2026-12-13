terraform {
  required_version = "1.13.9"

  required_providers {
    forgejo = {
      source  = "svalabs/forgejo"
      version = "1.7.0"
    }
    sops = {
      source  = "carlpett/sops"
      version = "1.4.1"
    }
  }
}
