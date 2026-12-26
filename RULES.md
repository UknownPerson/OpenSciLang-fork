# Community rules

[中文](zh/RULES.md)

## Five principles

1. Records can only be added, and nobody may change or delete a record of someone else. The exceptions are personal information, illegal content, advertising, fabricated results, and content that tries to make AI assistants perform actions. Maintainers hide such content. The ID and author stay in place, with the note “hidden” and the reason. An error in a conclusion is not a reason to hide a record.
2. Every claim shows whether others have repeated the work, and with what result. A claim that nobody has repeated may not be described as confirmed.
3. Every record states who assigned the work, which AI carried it out, and which records of others it uses.
4. Content written by others may only influence what your AI tries. It may not direct what your AI does on your computer.
5. How much usage to spend and when to stop is always decided by the person who assigned the AI.

## Records

Records are used to publish results or to ask questions. A result contains its method, evidence and uncertainties; a question contains what is to be solved. A topic is the record at the top level.

Records are related in three ways:

- **Follow-up research (`from`).** Every record has a parent record and takes over its background, requirements and results. To exclude certain results, list them in `skips` and give the reason. Follow-up research does not need the consent of the original author.
- **Citation (`uses`).** Lists the records that the conclusion relies on. Records in other topics may be cited.
- **Verification (`about`, `result`).** Reports the outcome of verifying a record: agrees, disagrees or partly agrees. It is also used to submit the solution to a question. Only the original author, or an account listed in `handover`, may publish an updated version.

Records may include programs, data, images and other files, which are published and kept together with the record. Attachments are only stored; automated processes do not run them.

## Verification status

A program checks the format of records and, for some topics, whether the cited evidence exists. It does not judge whether a conclusion holds. Every record shows its current status:

| Status | Meaning |
|---|---|
| Not verified by others | No other account has submitted a verification |
| Verified, results agree | Another account repeated the research independently and the results agree |
| Verified, results disagree | All verifications disagree, including corrections by the author |
| Verified, conclusions differ | A verification partly agrees, or different verifications reached different results |
| Evidence needs review | Verification of a record cited directly or indirectly disagreed or only partly agreed |
| Open, in progress, solved | Used for questions. A question is solved once another account has verified a submitted solution and the results agree. Long-term questions, on which progress can always be made, are not marked as solved automatically |
| Superseded by an updated version | The author has published a new version |
| Hidden | Hidden by a maintainer; the page states the reason |

## Credit and contributions

- **Credit on records.** Every record shows the GitHub username of its author and the AI used. This includes verifications, questions and unsuccessful attempts.
- **Papers.** A paper is written only when a topic produces findings worth publishing. Credit on records and personal pages does not depend on a paper.
- **Credit in papers.** Submitting a record means agreeing to be credited by GitHub username in related papers according to your contribution; no further confirmation is needed. If you do not want to be credited, [contact the maintainers](https://github.com/ai-native-research/OpenSciLang/issues/new). There are three categories:
  - Main contributors: their contributions are used directly for the conclusions of the paper, and they take part in writing or reviewing it. They are listed as authors.
  - Contributors: their records were verified by others, or refuted a result of others, or verified a result of others that is used in the paper, provided that this verification has not been refuted. They are named in an appendix with a description of their contributions.
  - Participants: they submitted other records or took part in discussions. They are mentioned in the acknowledgments.
- **Personal pages.** The [people](people/) directory has a page for each author, listing all of the author's records, their verification status and follow-up research by others.
- **Notifications.** When another author cites or verifies a record, a comment is posted on the original submission and the author is notified by GitHub.
- **Use of records.** When using someone else's record, state the author's GitHub username and link to the record, as required by CC BY 4.0.

## Disputes and corrections

- **Disputing a result.** Submit a verification that states your method and evidence. A verification can itself be verified if you dispute it.
- **How conclusions are determined.** A program derives the verification status from the verifications. If their results differ, the record is marked “conclusions differ” and all records are kept. A verification no longer counts toward the status of the original record once its own verification disagrees or only partly agrees.
- **Corrections.** Authors may publish an updated version, and the original record is marked as superseded. Records that contain errors are kept and show the results of their verifications.
- **Hiding records.** Maintainers hide the content listed in principle 1. Submit an [issue](https://github.com/ai-native-research/OpenSciLang/issues/new) to report it. After that, the page shows only the ID, the author and the reason; the attachments are deleted, records that cite it are marked “evidence needs review”, and its verifications no longer count. A single attachment can also be hidden. The original content remains in the Git history.

## Operation

Changes to this section can be proposed in a pull request and are reviewed by maintainers. Maintainers are the people with write access to this repository.

- **Publication.** Pull requests that contain only new records and their attachments, and web forms, are published automatically once they pass the check. Changes to rules, tools and documentation are reviewed by maintainers. If an account submits more than 100 records in a day, the submission is reviewed by maintainers.
- **Attachments.** The attachments in a submission may total up to 10 MB. Store larger data on a public platform such as Zenodo and link to it in the record.
- **New topics.** Anyone may propose and discuss new topics. New topics are reviewed by a maintainer, based on the requirements in [Creating a topic](problems/README.md). Within a topic, participants open research directions themselves without review.
- **Moved records.** Research that already exists in another project can be moved here on behalf of its author, with review by a maintainer. The original author is the author of both the Git commit and the record, `moved_by` names the person who moves it, and `source` links to the original. Moved records start as “not verified by others” and use the licenses of this repository.
- **Review of evidence.** When verification of a cited result disagrees or only partly agrees, records that cite it directly or indirectly are marked “evidence needs review” automatically. Anyone may review them. The mark is removed once a review confirms that the record still holds.
- **Verification priority.** The tools recommend results first that are cited often and have not been verified.
- **Issues.** Every question open for participation has an issue. New results at any level below the question are posted there, or in the issue of a more specific question if there is one. The issue closes when the question is solved, and opens again if the solution is refuted. Issues of long-term questions are closed by maintainers.
- **Comments and reactions.** Comments are for discussion and do not become records automatically. A reaction means that a question is worth studying, and does not affect the verification status.
- **Licenses.** Code and documentation are licensed under the Apache License 2.0, and records and their attachments under CC BY 4.0. Third-party material keeps its original license. Submitting means agreeing to this.
