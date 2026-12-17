# Loose Ends

Check a Markdown vault for unresolved wikilinks, duplicate targets and notes without incoming links. The checker only reads files.

## Try the coastal survey

With Python 3.9+ in the extracted repository, run

```sh
python3 check.py sample
```

The crew renamed **Tide chart** to **Tides**. Three references still point to the old name.

```text
4 notes / 5 findings
broken     North/Log.md:3:1  [[Tide chart]]
broken     South/Log.md:2:1  [[Tide chart]]
broken     Survey.md:3:1  [[Tide chart]]
ambiguous  Survey.md:4:1  North/Log.md, South/Log.md
orphan     Tides.md:1:1
```

Change the three targets to `Tides`, preserving their headings and aliases. On line 4 of Survey, specify `North/Log` or `South/Log`. Run again to check your repairs.

## Your vault

Run `python3 check.py "/path/to/vault"`. Locations use one-based lines and character columns. An orphan points to the start of its file. Exit codes are 0 for clean, 1 for findings and 2 for input errors. Run tests with `python3 -B -m unittest`.

The index matches case-insensitive path suffixes in UTF-8 Markdown files. A link like `[[North/Log#Dawn|visit]]` checks the note only. Local heading links, hidden paths, symlink files and fenced code are skipped. Only a unique link from another note prevents orphan status.

Reporting every ambiguous match avoids guessing which nearby file Obsidian would open. This can flag intentional duplicates. Inline code can count as a link. Standard Markdown links, frontmatter aliases, relative dot paths and heading existence are outside this check.
