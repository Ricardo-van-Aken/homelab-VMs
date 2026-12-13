# One repository for each entry in var.repositories, made empty: its
# content is pushed into it.
resource "forgejo_repository" "main" {
  for_each = var.repositories

  owner       = forgejo_organization.main.name
  name        = each.key
  description = each.value.description
  private     = each.value.private

  auto_init      = false
  default_branch = "main"

  has_issues        = true
  has_pull_requests = true
  has_actions       = false # no runner yet
  has_packages      = false
  has_projects      = false
  has_releases      = false
  has_wiki          = false

  # One way to merge, so the history reads the same everywhere.
  default_merge_style           = "merge"
  allow_merge_commits           = true
  allow_fast_forward_only_merge = false
  allow_manual_merge            = false
  allow_rebase                  = false
  allow_rebase_explicit         = false
  allow_squash_merge            = false

  # A merged branch stays, for corrections on the same branch.
  default_delete_branch_after_merge = false

  # Removing an entry archives its repository; the code stays.
  archive_on_destroy = true
}

# Changes reach main through a pull request only. A protected branch
# cannot be force-pushed or deleted.
resource "forgejo_branch_protection" "main" {
  for_each = { for name, repository in var.repositories : name => repository if repository.protected }

  repository_id = forgejo_repository.main[each.key].id
  branch_name   = "main"

  enable_push              = false
  block_on_outdated_branch = true
  # Forgejo lets nobody approve their own pull request.
  # TODO: 1 when a second person works here.
  required_approvals = 0
}
