# Dependency pinning

Every external input must be immutable. Never introduce a floating reference,
and when touching a pin, update the pin and its comment in the same change.

| Kind | Pin | Comment beside it |
|---|---|---|
| Base image in a Dockerfile | `FROM name:tag@sha256:…` | none; Renovate moves tag and digest together |
| Container image in Ansible vars | `name:tag@sha256:…`, as a folded scalar (`>-`) to keep lines short | none |
| GitHub action | full commit SHA | `# vX.Y.Z` |
| Galaxy role | git `src` + `scm: git` + commit SHA as `version` | `# X.Y.Z` |
| Galaxy collection | exact `version:` | none needed; published versions are immutable |
| Python package | exact `==` version, transitives included | grouped and annotated as in `docker/ansible/*/requirements*.txt` |
| Downloaded file | `checksum: sha256:…` on the download task, or checked with `sha256sum -c` in a Dockerfile | the release it came from |
| GitHub runner | `ubuntu-XX.04`, never `ubuntu-latest` | none |
| OpenTofu and its providers | exact `required_version` and `version`, no `~>` or `>=`; commit `.terraform.lock.hcl` | none; the lock file holds the checksums |

A tag next to a digest is documentation only: Docker ignores it and applies
no check. It is written anyway, in the `name:tag@sha256:…` form, because
Renovate reads the tag to find newer versions: on `FROM` lines (with a
digest alone it would follow `latest`, and it does not read `FROM ${ARG}`
at all) and in the Ansible vars. There it finds an image by its variable
name ending in `_image` and the folded scalar below it; keep both.

## Resolving a pin

Container image digest:

```sh
docker buildx imagetools inspect <name>:<tag> | grep Digest
```

GitHub action or Galaxy role commit for a tag:

```sh
git ls-remote https://github.com/<owner>/<repo> refs/tags/<tag> 'refs/tags/<tag>^{}'
```

A peeled `^{}` line means the tag is annotated; use that SHA. No peeled line
means the tag is lightweight and the first SHA is the commit.

OpenTofu provider checksums, after changing a version in `versions.tf`,
for every platform the configuration is run on:

```sh
tofu providers lock -platform=darwin_arm64 -platform=linux_amd64 -platform=linux_arm64
```

Downloaded file checksum, after confirming the response is the real file and
not an error page (check `content-length` or the size):

```sh
curl -sL <url> | sha256sum
```

## Deliberately not pinned

apt packages installed on the VMs. Ubuntu's archive moves with security
updates and unattended-upgrades is enabled on purpose.

The Minecraft server and Fabric loader jars: an exact version, but no
checksum. The pinned image downloads them and checks Mojang's own hashes.

## Bumping

Renovate (`.github/renovate.json5`) proposes updates once a release is two
days old, for GitHub actions, Python packages, Dockerfile base images, the
container images in Ansible vars and the NetBird download. For Alloy it
moves the version only: replace its two checksums in the same pull request.
Everything else is bumped by hand: one commit per bump, or one per related
group. Resolve the new digest or commit as above, update the version
comment where there is one, and let CI rebuild the images; their tags are
content hashes so nothing else changes.
