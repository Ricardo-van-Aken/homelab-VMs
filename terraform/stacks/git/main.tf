# The organisation that holds the repositories on the LAN's Forgejo. The
# account whose token signs in becomes its owner.
resource "forgejo_organization" "main" {
  name       = local.organisation
  visibility = "public" # to anyone who reaches the server, which is the LAN
}
