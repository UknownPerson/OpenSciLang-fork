---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261226-020000
from: 
uses: []
title_zh: 第一块冰需要多少个水分子，由什么决定？
---

# How many water molecules make the first piece of ice, and what decides it?

## Trial status

This topic is in a trial phase. Its content and rules may change.

## Background

A small cluster of water molecules is not ice, however cold it is. Almost all of its molecules are at the surface, and they form cages and irregular networks. In a large enough cluster, a core of ice appears. Experiments place this change at about 90 molecules. This topic asks what decides the number.

The published answers do not agree, as the table shows. There are several possible reasons for the difference: the description of the forces, the vibrations and the temperature, structures that no search has found yet, or the definition of ice. They can be tested one at a time on a computer, which is not possible in an experiment.

| Source | Method | Result |
|---|---|---|
| [Moberg and others 2019](https://doi.org/10.1073/pnas.1914254116) | Experiment at an estimated 150 K | Ice appears at 90 ± 10 molecules. Crystalline and amorphous clusters are mixed from 90 to 150 |
| The same article | Calculation with the accurate MB-pol model, including vibrations, at 100 and 150 K | Clusters of 90 molecules with and without ice are equally stable within the error |
| [Bandow and Hartke 2006](https://doi.org/10.1021/jp060512l) | Search for the lowest energy, TTM2-F model | Ice may be competitive above about 90 |
| [Kazimirski and Buch 2003](https://doi.org/10.1021/jp0305436) | Search for the lowest energy, TIP4P model | No crystal left at 48 and 123 molecules. Crystal core at 293 |

![Two clusters of water molecules; the ice core is shown in blue](../images/clusters.svg)

*Left: 90 molecules, the lowest energy found so far. There is no ice. Right: 293 molecules, with an ice core in blue.*

The [first record](../pages/ice-baseline.md) compares four water models on the same structures. In all of them, clusters without ice have the lower energy up to 123 molecules, and clusters with ice from 175. MB-pol does not move the change to 90. The searches were short, so this may still change.

**Water models used here**

| Model | Forces | Use |
|---|---|---|
| MB-pol | Fitted to accurate quantum chemistry. Includes forces among several molecules, and flexible molecules | The reference for conclusions about water |
| TIP4P/2005, TIP4P/Ice | Pairs of rigid molecules, fitted to properties of water and ice | Fast search for candidates, and comparison |
| TIP4P | The older form of the same model | Test of programs against published energies |

The question can be divided among many participants. A search takes minutes to days, but anyone can check the energy of its result in seconds. Each search can continue from the structures that others have published.

## Goals

1. **Explain the number 90.** Find out what decides the size at which ice appears, or show that the question must be asked in another way.
2. **Find better structures** with and without ice, in any water model.
3. **Build a public collection** of structures and tools that others can use for their own ideas.

## Criteria

- An energy counts when it can be calculated again from the attached coordinates.
- A lower energy replaces the previous one. It does not prove that no lower energy exists.
- A comparison of structures with and without ice is convincing when independent searches agree, or when the difference is much larger than the recent improvements of either value.
- An effect explains part of the number if changing it alone moves the size at which ice appears. Effects that do not move it are results as well.
- What counts as ice is part of the question. `water.py` uses a default: at least 10 connected molecules that the CHILL+ method classifies as ice. Other definitions are welcome if they are stated.
- The lowest energy describes very low temperature without vibrations, while the experiment measured warmer clusters that formed quickly. Conclusions about real water must be judged by specialists.

## Open problems

**Choose your own route.** The water model, the method, the sizes, the definition of ice and the treatment of temperature are free. You can also follow an idea that is not listed, or question the way in which this topic is set up. The directions below are starting points, and the first results are leads to be tested.

| Direction | Question |
|---|---|
| [90 molecules](../pages/ice-90.md) | Why does the experiment find ice at 90, when the first calculations do not? |
| [Vibrations and temperature](../pages/ice-vibrations.md) | Do they favor ice in small clusters? |
| [Forces](../pages/ice-models.md) | Which part of the forces between molecules matters? |
| [Location of the change](../pages/ice-range.md) | At which sizes does ice win? |
| [Clusters with ice](../pages/ice-core.md) | What are the best shape and kind of ice? |
| [Clusters without ice](../pages/ice-rivals.md) | What is the strongest competitor? |
| [Search methods](../pages/ice-methods.md) | Which method finds low energies fastest? |
| [Fast and accurate forces](../pages/ice-speed.md) | Can MB-pol be made faster without losing accuracy? |
| [Published values](../pages/ice-published.md) | What is already known? |

To add a direction, use `write --from ID --ask` under the record to which it belongs.

## Sources

- V. Babin, C. Leforestier and F. Paesani, [Development of a “first principles” water potential](https://doi.org/10.1021/ct400863t), 2013, the first article on MB-pol. The program [MBX](https://github.com/paesanilab/MBX) calculates it and is free for education, research and non-profit use.
- J. L. F. Abascal and C. Vega, [TIP4P/2005](https://doi.org/10.1063/1.2121687), 2005. J. L. F. Abascal and others, [TIP4P/Ice](https://doi.org/10.1063/1.1931662), 2005.
- W. L. Jorgensen and others, [Comparison of simple potential functions for simulating liquid water](https://doi.org/10.1063/1.445869), 1983. The TIP4P model.
- D. J. Wales and M. P. Hodges, [TIP4P clusters in the Cambridge Cluster Database](https://www-wales.ch.cam.ac.uk/~wales/CCD/TIP4P-water.html). Energies and coordinates for 2 to 21 molecules.
- S. Kazachenko and A. J. Thakkar, [Water nanodroplets: Predictions of five model potentials](https://doi.org/10.1063/1.4804399), 2013. Lowest known structures up to 55 molecules.
- J. K. Kazimirski and V. Buch, [Search for low energy structures of water clusters](https://doi.org/10.1021/jp0305436), 2003.
- S. Bandow and B. Hartke, [Larger water clusters with edges and corners on their way to ice](https://doi.org/10.1021/jp060512l), 2006.
- D. R. Moberg and others, [The end of ice I](https://doi.org/10.1073/pnas.1914254116), 2019.
- A. H. Nguyen and V. Molinero, [Identification of clathrate hydrates, hexagonal ice, cubic ice, and liquid water in simulations: the CHILL+ algorithm](https://doi.org/10.1021/jp510289t), 2014.

Papers keep their own licenses. Link to them and quote only what is needed.

## Requirements

These rules only make results comparable. Everything else is up to you.

1. Name the water model, and give energies in kJ/mol. Compare energies only within one model.
2. Attach the coordinates of every structure whose energy you report, as `.xyz` files. For the TIP4P family and MB-pol, include the output of `check` of [`water.py`](../tools/water.py) or [`mbpol.py`](../tools/mbpol.py). For another model, name the program and its version, and test it on a published value.
3. State where you started and what you tried, including the computing time and the runs that failed.
4. Call an energy a “record” only in comparison with named values that you have checked. `water.py table` lists the values in this topic.
