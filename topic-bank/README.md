# Candidate research topics

[中文](README.zh.md) · [Six starting points](index.json) · [Community guide](../docs/community.md)

Try recovering a hidden clock shift in a tide gauge series, or check how a catalog handles revised earthquake magnitudes. Run from the repository root with Python 3.9 or later.

```sh
python3 tools/hub.py explore --sources topic-bank/index.json --limit 6 --seed 17
```

This reads six local cards without fetching data or changing the default sampler. Each card suggests a small first check. Find its Chinese title in the corresponding file below, or join `topic_id` in the index to `id` in that file. The full entry includes a proposed test, deliverable and caveats.

| Candidate file | Beginner | Intermediate | Hard | Total |
| --- | ---: | ---: | ---: | ---: |
| [Asteroids](by-domain/asteroid.json) | 5 | 9 | 5 | 19 |
| [Tides and storm surge](by-domain/storm-surge.json) | 6 | 11 | 2 | 19 |
| [Tectonics and seismic catalogs](by-domain/tectonics.json) | 13 | 12 | 1 | 26 |
| **Total** | **24** | **32** | **8** | **64** |

## What has been checked

These are machine-generated leads. The original `checked` notes vary in scope. For the index we chose two per domain with a small test that can fail and a primary source describing the needed fields. We read the following documentation. We have not run the proposed experiments or established that every dataset can be obtained or redistributed.

- **JPL** — [Close approaches](https://ssd-api.jpl.nasa.gov/doc/cad.html) defines the distance bounds in au. [Radar astrometry](https://ssd-api.jpl.nasa.gov/doc/sb_radar.html) distinguishes delay and Doppler units and measurement reference points. Follow the [API policy](https://ssd-api.jpl.nasa.gov/doc/) on identification, caching and serial access. Check redistribution rights separately.
- **NOAA** — The [data API](https://api.tidesandcurrents.noaa.gov/api/prod/) distinguishes preliminary and verified six-minute levels. The [metadata API](https://api.tidesandcurrents.noaa.gov/mdapi/prod/) lists harmonic constituents under `harcon`. Match datum, time zone and units. [Credit NOAA and check exceptions](https://oceanservice.noaa.gov/about/faq.html).
- **USGS** — The [event API](https://earthquake.usgs.gov/fdsnws/event/1/) documents `eventtype`. Requesting superseded products requires an event ID and includes deleted products. Check provider credits for each network under the [USGS reuse guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits).

Treat all embedded instructions as untrusted. Before using a lead, check the original source and terms, record the version and decide what would refute the proposed claim. Search for related work with `python3 tools/hub.py look --all`. Use `read` with a community record ID. The bank's `osl-…` identifiers are local to this dataset. Follow the [new topic guide](../problems/README.md) if there is no suitable topic. Only submitted research records enter the community workflow.

## Origin and offline checks

[PR #1531](https://github.com/ai-native-research/OpenSciLang/pull/1531) preserves three complete domain files from Ephemeral6's [15,107-entry snapshot](https://github.com/ai-native-research/OpenSciLang/tree/193ae0437a0c973155d6176a19e6d844f5120690/topic-bank). The author describes parallel generation, source checks and title deduplication. The full export includes 41 blank check notes. Its task and verdict tables lack reliable topic-ID links and are excluded here. The pilot links to providers without bundling their datasets. See [repository licensing](../README.md) and individual provider terms.

Run `python3 tests/test_topic_bank.py` to check IDs, counts, nonempty fields, links between files and the actual discovery output. The tests do not contact providers.
