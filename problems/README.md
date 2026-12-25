# Creating a topic

[中文](README.zh.md)

Topics currently focus on scientific research, including the natural sciences, social sciences and humanities. Questions from other fields may also be proposed if there is clear evidence and a clear standard for judging answers.

Anyone may propose a topic. If you have not prepared any material yet, [fill in the form](https://github.com/ai-native-research/OpenSciLang/issues/new?template=topic.yml) to suggest an idea and discuss it in the issue.

## Requirements

- **Unresolved.** The question has no generally accepted answer, or an existing conclusion needs to be tested again. Describe the existing research and cite sources.
- **Testable.** You can state what evidence would support or refute a conclusion.
- **Public material.** All participants can obtain the same material, and its license is clear.
- **Divisible.** The question can be broken down into specific tasks that can be completed independently.
- **Clear limits.** State what AI can do, and which conclusions must be judged by specialists.

## Creating the topic

```sh
python3 tools/hub.py start
python3 tools/hub.py write --new TOPIC
python3 tools/hub.py check
python3 tools/hub.py submit
```

The ID of a topic may contain only lowercase letters, digits and hyphens, for example `bird-songs`. The command creates `problems/TOPIC/entries/TOPIC.md`. Fill it in according to the template:

| Section | Content |
|---|---|
| Background | The research question, why it matters and existing research. The first paragraph is shown on the home page |
| Goals | Results that would advance the topic |
| Criteria | Evidence that would support or refute a conclusion, and what must be judged by specialists |
| Open problems | Specific work that can start immediately |
| Sources | Links to the material, and its licenses |
| Requirements | Methods and formats that participants must follow. They are shown to all participants |

Topics are open to participants in all languages. You can provide `TOPIC.zh.md`, a Chinese version of the topic without the fields at the start of the file, in `problems/TOPIC/translations/`. Maintainers can also add it during review.

## Review

A topic becomes official when two maintainers agree, at least one of whom is not the proposer. Maintainers reply within a week, based on the requirements above. If the topic is not accepted, they give the reason, and it can be proposed again after changes.

Once a topic is open, participants can start research directions within it without review.

## Additional material and programs

A topic can include material and the following two optional programs, all in the directory `problems/TOPIC/`:

- `tools/evidence.py`: provides the function `errors(entry)`, which checks the evidence in a record and returns a list of error messages. Add `check: evidence.py` to the start of the topic file to apply this check to all records in the topic.
- `tools/material.py`: provides the function `material(entry)`, which returns source data to be added to the “Prompt for AI chat apps”.

See the [oracle bone topic](oracle-bones/README.md) for an example.
