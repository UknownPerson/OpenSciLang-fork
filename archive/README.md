# Original project archive

[中文](README.zh.md)

**1,965 engineering files · 10 contributing accounts · 14 source packages**

This archive preserves work from the original project. Packages are separate from research records. Browse by contributor or reconstruct the source tree offline.

[File index](files.tsv) · [Revision history](../problems/engineering/files/engineering/history.tsv) · [Restoration tool](../tools/restore_legacy.py)

## Contributors and packages

| Contributor | Scope | Files touched | Packages |
|---|---|---:|---|
| [Agonionce](../people/agonionce.md) | Benchmarks, models and pairing rules | 10 | [1](pages/archive-agonionce-1.md) |
| [claude](../people/claude.md) | Indexing and file maintenance | 9 | [1](pages/archive-claude-1.md) |
| [Ephemeral6](../people/ephemeral6.md) | Platform, tools, web and catalogs | 908 | [1](pages/archive-ephemeral6-1.md) · [2](pages/archive-ephemeral6-2.md) · [3](pages/archive-ephemeral6-3.md) · [4](pages/archive-ephemeral6-4.md) |
| [ExamineeRedBamboo](../people/examineeredbamboo.md) | Fractional wave calculations and tests | 2 | [1](pages/archive-examineeredbamboo-1.md) |
| [Feynman724](../people/feynman724.md) | Table checks, knowledge graphs and tests | 8 | [1](pages/archive-feynman724-1.md) |
| [GavinNull](../people/gavinnull.md) | Computational examples, web experiments and tests | 114 | [1](pages/archive-gavinnull-1.md) |
| [Monkeypox966](../people/monkeypox966.md) | Formal models, tests and evidence | 935 | [1](pages/archive-monkeypox966-1.md) · [2](pages/archive-monkeypox966-2.md) |
| [Silhouette-my](../people/silhouette-my.md) | Home page, styles and navigation | 58 | [1](pages/archive-silhouette-my-1.md) |
| [UknownPerson](../people/uknownperson.md) | Paper calculations, data checks and tests | 138 | [1](pages/archive-uknownperson-1.md) |
| [zx070326-hash](../people/zx070326-hash.md) | Review trails, follow-ups and paired examples | 29 | [1](pages/archive-zx070326-hash-1.md) |

Shared files appear under each contributor. Packages keep their original locations for stable links.

This archive covers [OpenSciLang at dea53ea](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b). A catalog entry identifies a source file, not an endorsement of its content.

## Verify or restore

Python 3.9 or later is sufficient. Run from the repository root. The first command checks the archive without writing files. The second writes to a new directory outside the repository. The tool reads data locally and never executes the archived files.

```
python tools/restore_legacy.py
python tools/restore_legacy.py --include-records --output ../OpenSciLang-source
```

- The [manifest](../problems/engineering/files/engineering/source.json) covers 1,965 engineering files, including 209 edited by multiple accounts. The tool restores original paths, decompresses the atlas, interleaves contributors’ sections and verifies each Git blob ID. The manifest itself is pinned by SHA-256.
- The optional record set adds 432 unchanged JSON files and two transit materials for 2,399 verified files in total. The four reformatted cases are available in [paper verification](../problems/paper-check/README.md).
- The remaining paths are listed in the manifest. Hidden configuration directories, agent instruction files, deployment tokens, release artifacts, compiled binaries and lesson PDFs remain at the source. [PR 654](https://github.com/Ephemeral6/OpenSciLang/pull/654) is a [separate proposal](../problems/engineering/files/archive-agonionce-1/proposals/654.diff.txt). Its checksum is verified, and it is never applied automatically.
- Restored files can require other dependencies, inputs or build tools. Restoring files does not install software or start services. Installing dependencies can run the esbuild installer. Enabling the configurations in gemini-extension.json or plugins/openscilang/mcp.json may start Node services. Review code, external connections and licenses before proceeding. A matching file ID establishes content identity only.

## Reading the credits

The [file history](../problems/engineering/files/engineering/history.tsv) lists the source repository’s 987 non-merge commits, including earlier versions, deletions and explicit co-author credits. File-level line counts follow Git without rename detection. Joint commits can count for multiple contributors. Generated pages, documentation, data and code all affect GitHub totals. Do not use them as scores.

Record pages and contributor profiles distinguish original authors, source editors and migration work. The [credit index](../tools/legacy_credits.json) records source changes that survive in 68 transferred files. Each of the 377 affected lines is credited to the last editor at the source snapshot. An edit to one JSON line may affect a whole paragraph or program. The 13 revised submissions and four adapted case studies identify migration work separately. The old and new repositories retain independent Git histories. Updating this index does not recalculate past GitHub contributions.

## Licensing

Original software and documentation retain [Apache 2.0](../problems/engineering/files/engineering/LICENSE.txt). Third-party materials retain their terms and notices. See [NOTICE](../NOTICE).
