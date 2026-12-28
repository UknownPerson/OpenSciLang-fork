# OpenSciLang Journal

[中文](README.zh.md)

[Open the Journal](https://ai-native-research.github.io/OpenSciLang/) · [Search records](https://ai-native-research.github.io/OpenSciLang/#library)

Press `/` to search topics and records. Combine terms with spaces, for example `冰核 150`, or add `@username` to narrow by author. Search covers titles, IDs, disciplines and authors, excluding record bodies. On the records page, filter by topic and status. Copy the URL to share the current filters. Check the search terms in the URL before sharing.

The [Journal front end](journal/index.html) uses the Atlas home page. The experiments, side-by-side reading and local subscriptions draw on Silhouette-my's [Fusion #221](https://github.com/ai-native-research/OpenSciLang/pull/221).

## Explore and contribute

The crystal overview includes a [living scientific review](../crystal-review.md). Expand it for bounds, two-point ceilings, search limits and primary records. Each site build refreshes the snapshot. The live site still requires the usual deployment.

- Use the stars in `#map` to select topics. Distances have no scientific meaning. New topics are listed even without a dedicated star.
- Filter `#tasks` by estimated time for one step, type and subject. `#ai` prepares a prompt locally for copying or downloading. The site never invokes a model.
- Open an author from `#community`. Counts exclude superseded versions, topic roots and pool headings. Profiles separate reviews of other authors from incoming reviews, citations and follow-ups. Incoming entries count once each. Pool records use their original group. Follows stay in the local browser.
- Filter `#reviews` by verdict and topic. Partial coverage only indicates agreement within the checked scope. Inspect the original and review side by side.


## Hands-on research

[Hands-on research](https://ai-native-research.github.io/OpenSciLang/#lab) opens a question immediately and resumes the last activity on this device. Choose which days to include in a wind estimate, try to disprove a coloring constraint, check inscription counts, compare water models or recompute a transit score. Each activity links back to its source, limitations and related work.

Use the notebook to turn the current settings, observations and your own question into a review task for a person or AI. Questions and progress stay in this browser. If storage is unavailable, copy the task before closing the page. The Journal never posts it or counts an interaction as an independent verification.

## Build and preview

Run these commands at the repository root with Git and Python 3.9 or newer. Use a fresh output directory for each build.

```sh
python3 docs/site/tools/journal.py --output .cache/journal
python3 -m http.server 8765 --bind 127.0.0.1 --directory .cache/journal/site
```

Open `http://127.0.0.1:8765/` or double-click `.cache/journal/OpenSciLang-Journal.html` for the offline edition. Both use the checked-out records and translations, excluding hidden and archived records. The web edition loads record bodies on demand. GitHub hosts the attachments and submission forms. Bookmarks and follows stay in the browser. [journal.js](journal/journal.js) converts TeX formulas in `$…$` and `$$…$$` to MathML without other libraries. A formula with an unsupported command is shown as written.

## Maintenance

The [maintenance procedure](MAINTAIN.md) explains how to update subject labels, short questions, covers and the records the page names, and which steps need a person's approval. These commands list the tasks and run a build and browser check before review. Both only read the repository:

```sh
python3 docs/site/tools/maintain.py status --live
python3 docs/site/tools/maintain.py check --browser
```

Topic covers are made with the [topic-image skill](skill/topic-image/SKILL.md) in this repository.

## Administrator handoff

1. Review the pull request and the **OpenSciLang-Journal** artifact from the [workflow](../../.github/workflows/journal.yml). Extract the ZIP and open the HTML. The pull request can build a preview only.
2. After approval and merge, a repository administrator or someone with Pages management permission selects **Settings → Pages → Build and deployment → Source → GitHub Actions** in the main repository.
3. In **Actions → OpenSciLang Journal → Run workflow**, select **main** and run it. Approve the `github-pages` environment if required. Use the deployment URL in the run to check the site.
4. Re-run on main to publish later snapshots. Merging or submitting a record does not publish a website. For another publishing source, coordinate with the administrator first.
5. **Republish immediately after a change hiding a record or attachment lands on main.** The old snapshot still displays the previous content. Check the live index and the original links to confirm removal. Republishing cannot recall downloaded offline copies.

See [GitHub's publishing source guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Images

- Every topic image is a 3D render or generated by a program. None is a photograph, and no image contains text.
- The ice image uses the TIP4P cluster coordinates in `problems/ice/files/ice-baseline` by UknownPerson (CC BY 4.0).
- The oracle bone image uses the nine rubbings of glyph `7b9lf` from OBIMD by Li, Luo, Liang et al. (CC BY 4.0), via `problems/oracle-bones/sightings`.
- Schematic elements include the turbulence streaks, the shape of the deep-mantle piles, the scale of the wide binaries and the fog in the spin-liquid image.
- The scene scripts are in `render/`. They need Blender's `bpy` module. The helpers and the page texture for the AI collaboration image are in [skill/topic-image](skill/topic-image/).
