# Comments and documentation

Everything is concise, unambiguous and readable for a human: whole
sentences in everyday words, and no more of them than the reader needs.

## Comments

A comment documents the lines below it, in that file, and nothing else. How
a feature works across the system belongs in a rule or next to the
variable in the role's `defaults/main.yml`, not in a template or an
inventory file. One or two lines is the norm.

The keys of a dict or of a list's entries go in a table in the service's
guide, and the comment names that guide.

Anything the maintainer has to do goes in its own `# TODO: ...` line, kept
apart from the comment that documents the setting:

```yaml
# Mojang's End User License Agreement, https://aka.ms/MinecraftEULA.
# TODO: read it and set to true to agree; the role stops while it is false.
minecraft_eula: false
```

## Where a text goes

| Text | Goes in |
|---|---|
| what the repository is, the list of services, the full setup | `README.md` |
| one service: its machines, settings, setup and operation | `docs/services/<service>.md` |
| a procedure of a service that is too long for its guide | `docs/services/<service>-<topic>.md` |
| a subject across services: secrets, cloud resources, development | `docs/<topic>.md` |
| how we build things: a convention every change follows | `rules/<rule>.md`, with a line in `AGENTS.md` |

A fact is written once and linked from elsewhere.

## A service's guide

The same headings in every guide, in this order. A heading with nothing
under it is left out.

| Heading | Holds |
|---|---|
| title and one paragraph | what the service is |
| Machines | a table: machine, address, what it is |
| Settings | a table: file, variable, what to set |
| Set up | the commands |
| Addresses and ports | the names it is reached at, and the open ports |
| Operating | day-to-day commands |

## Writing

The docs are written for other people who clone the repository.

* Write what a reader does and what is true afterwards. Leave out anything
  that only restates what a role obviously does.
* A table or a numbered list instead of a paragraph, wherever the content
  is a list.
* The encrypted files in `inventory/` are the maintainer's own secrets:
  say "write X with `sops edit`", never call them placeholders.
* Spell an abbreviation out where a file first uses it: "Virtual Private
  Network (VPN)".
* Each command in its own code block.

## Markdown

GitHub's own syntax, no HTML.

| For | Use |
|---|---|
| something the reader must not miss | an alert: `> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]` |
| how machines connect | a `mermaid` diagram |
| the software a guide is about | a badge under its title |

`[!CAUTION]` is for what destroys data, `[!WARNING]` for what breaks or
exposes something.
