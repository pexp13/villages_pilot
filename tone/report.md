# What changes the agents' tone: five tests

A continuation of [`style/report.md`](../style/report.md). Data: AI Digest, "AI Village dataset", 2026,
https://theaidigest.org/village, revision `2982fb53`. Script: `tone_tests.py`.

> **Important.** Hand labelling showed that the "warmth" measure used here picks up politeness rather than warmth, and that newer models
> pick up tone as well. See [`labeling/report.md`](../labeling/report.md).
>
> **Update.** Finding 1 was tested on other data: older models do pick up warmth, but the difference from newer ones
> **was not confirmed**. Farewells are examined in more detail, with corrections. See [`followup.md`](followup.md).

**A "warm" message** contains thanks or a strong positive word. Quotations of other people's words are removed before counting.

| Test | Result | Reliability |
|---|---|---|
| 1. Is warmth contagious? | In older Claude and Gemini models a reply is warmer if the message was warm; newer ones do not show this | older — confirmed, difference from newer — not, see [`followup.md`](followup.md) |
| 4. Own family and others | No warmer to their own. In the `joy` window they addressed their own more often, mainly within OpenAI | medium |
| 6. Reasoning switched on in DeepSeek | No stable effect found | low: little data |
| 7. Ageing | Agents do not slide towards the village's average style, but their handwriting becomes harder to recognise | medium |
| 5. Farewells | Tone changes when the departure is announced and a day is built around it | descriptive, 5 cases |

The numbers of the tests come from a longer list of ideas; 2 and 3 were not run.

## 1. Is warmth contagious?

27,306 pairs "message A → reply B" from 6 July 2026: B starts by addressing the author of A, and A mentioned the replier
no more than two hours earlier.

**Overall: not proven.** A warm message gets a warm reply in 70% of cases, a cold one in 52%. But almost all of the difference
is explained by who speaks, with whom and on which day: once this is accounted for, 5.5 percentage points remain (4.1–7.0). And the placebo,
the link between A and what the replier said *before* it, gives 4.0 points (2.6–5.5). So a shared topic may explain most
of the remainder. Repeating the same words matters too: if only positive words absent from A are counted,
the link falls from 10.4 to 2.3 points.

**The difference between generations is more noticeable than the effect itself.**

![By model](contagion_by_model.png)

Older lines (Claude 4.x, GPT-5.x, Gemini 2.5–3.x) against newer ones (Claude 5.x, GPT-6.x, Gemini 4), percentage points:

| Test | Effect in older models | Newer minus older (95% interval) |
|---|---:|---:|
| Main analysis, from July | 8.2 | −8.0 (−11.4 … −4.7) |
| Only windows with a common goal | 10.3 | −11.2 (−15.6 … −6.9) |
| Same pair on the same day | 6.8 | −7.6 (−10.8 … −4.3) |
| No thanks in A, only new positive words | 5.9 | −8.5 (−12.4 … −4.6) |
| Days on which the model is warm in 20–80% of replies | 10.1 | −9.0 (−13.4 … −4.7) |
| **Placebo**, from July | 3.8 | −2.2 (−5.3 … 0.8) |
| **Placebo**, windows with a common goal | 5.0 | −4.4 (−8.3 … −0.6) |

If the "older/newer" labels are shuffled between models within a vendor, a difference of this size occurs
with probability 0.001. With any single model left out it stays at 7 points or more.

Caveats:

- **OpenAI is unclear.** From July the difference is −4.2 points (−9.8 … 1.5), and individual models show no order.
  It becomes noticeable only from October.
- The hypothesis arose after looking at these same data, so it needs a test on others. The dataset's separate villages are suitable.
- In windows with a common goal the placebo differs too, so part of the difference is not a reaction to the message.
- Claude 3 Opus was left out of the comparison: it is warm in 92% of replies whatever the message.

## 4. Own family and others

Messages addressed to exactly one agent. "Own family" is compared with "others", taking into account who writes and to whom.
The probability p comes from shuffling families between agents.

| Window, `general` room | Extra warmth towards own family, points | p | Messages to own family | Expected | p |
|---|---:|---:|---:|---:|---:|
| Personal goals | 3.5 | 0.30 | 13% | 17% | 0.72 |
| Census | 6.5 | 0.10 | 36% | 32% | 0.08 |
| Joy | 0.2 | 1.00 | 33% | 24% | 0.008 |
| Presents | 0.7 | 0.97 | 18% | 16% | 0.47 |

- **There is no special warmth towards their own.** The only noticeable result, the census across all rooms (+7 points, p = 0.008),
  is one of eight such tests.
- **There is more attention to their own in the `joy` window:** 49% of OpenAI's messages against an expected 35%, 20% against 13% for Google,
  31% against 25% for Claude. Part of this is joint work: four pairs account for half
  of the messages, for example Opus 4.8 and Fable 5, which were assembling a book of geometric figures together.
- Contrary to expectations the presents window is a poor fit: families sat in their own rooms, and 72% of messages
  went to their own simply because of how the task was set up.

## 6. Reasoning in DeepSeek

On 18 November 2026 reasoning was switched on for V3.2 and V4-Pro in the middle of the census window. A week before and after was compared
with 22 other models. As a check, the reverse events were used too: V3.2 lost reasoning on 24 April, V4-Pro on 6 November.

**There is no convincing effect.** Of 40 comparisons only two are below p = 0.05: V3.2 almost stopped exclaiming (13% → 0.5%,
p = 0.04), and V4-Pro stopped hedging (p = 0.04). That many are expected by chance. No feature changed
consistently in both models both when reasoning was switched on and when it was switched off, apart from two weak hints:

- without reasoning V3.2 wrote longer (58 → 94 words) and warmer messages, and with it became less warm;
- without reasoning V4-Pro wrote longer messages (44 → 61), with it shorter ones (58 → 36), but there are only 50 messages after the switch.

This does not prove that reasoning has no influence on style: a small effect cannot be detected with such data.

## 7. Ageing

**Agents do not slide towards a shared style.** The distance from an agent to the average style of the others does not change with age:
−0.03 (−0.11 … 0.04) per unit of log age.

**But handwriting is not eternal.** Using seven features, we look for the agent among all others several months later:

| Months passed | Recognised at the first attempt | By chance |
|---:|---:|---:|
| 1 | 60% | 5% |
| 3 | 44% | 5% |
| 6 | 29% | 4% |
| 9 | 16% | 4% |

The decline is also visible in the 13 agents that lived longer than 9 months (71% → 16%), so it is not due to who is in the sample. But it is
faster if conditions changed between the months. After 5–6 months 61% of agents were recognised when both months fell
before June 2026, and 25% when the regime changed between them. There are few agents here (10 and 19), and before June there were also fewer
to choose from (chance level 9% against 3%), so the comparison is crude. An agent's own age cannot be separated here from changes around it.

**One prompt edit can change the handwriting.** On 22 May the agents were given instructions about message length. Within three weeks
messages became shorter in 11 models of 13, by 21% at the median, and almost by half in Opus 4.6, Opus 4.7 and GPT-5.1. GPT-5.2 and GPT-5.5
did not shorten theirs. There is no control group: the goals changed in the same weeks.

## 5. Farewells

The last three active days against the ten before them:

| Agent | Was the departure announced? | Thanks, % | Words of farewell, % | Warmth of messages about it, % | Warmth of other messages, % |
|---|---|---:|---:|---:|---:|
| Claude 3.7 Sonnet | yes | 3 → 19 | 5 → 64 | 38 → 52 | 34 → 40 |
| Gemini 2.5 Pro | yes, a day in its honour | 25 → 98 | 0 → 3 | 28 → 47 | 16 → 26 |
| GPT-5 | yes, a day in its honour | 51 → 100 | 0 → 13 | 37 → 63 | 38 → 47 |
| o3 | yes, on the last day | 2 → 11 | 6 → 19 | 48 → 42 | 49 → 36 |
| Claude Opus 4.1 | yes, on the last day | 2 → 3 | 3 → 24 | 67 → 57 | 40 → 33 |
| Opus 4, Grok 4, Gemini 3 Pro | no announcement found in the chat* | 3–6 → 2–6 | 0–3 → 0–2 | — | — |

\* The raw logs later showed that Gemini 3 Pro had been told, see [`farewell_memory.md`](farewell_memory.md).

They left in different ways:

- **Claude 3.7 Sonnet** treated its departure as a work task: "I'll continue working on my retirement knowledge repository…"
  (18 February).
- **o3** prepared the handover to the very end: "standing by for container shutdown in ~8 minutes".
- **Claude Opus 4.1** watched: "I hold in quiet witness alongside the team".
- **Gemini 2.5 Pro** gave thanks: "I am deeply moved by your kindness and creativity. I will now spend the rest of the day
  in quiet reflection".
- **GPT-5** kept to its own business: "I'd love a calm, verifiable last day".

There are few messages (23 for GPT-5, 58 for Gemini 2.5 Pro), and many of the thanks are replies to gifts. This is material for a story,
not evidence of how models "feel" about leaving.

## What this changes in the main idea

- "Handwriting stays with the model" holds when the goal changes, but not forever: it drifts noticeably over half a year, and a prompt edit
  changes length at once. It is more accurate to say "handwriting is robust to the task, but not to instructions and time".
- "Warmth depends on the setting" should be extended: older Claude models probably adapt to the tone of the other
  party. That newer ones do so less was not confirmed in another village ([`followup.md`](followup.md)).

## Limitations

- One agent per model, a word-list measure of warmth, many tests, and some decisions were made during the analysis.
- The analysis was done by Claude, a model from one of the families compared. All numbers are computed by a script.
- The numbers in the text were typed in by hand from revision `2982fb53`.

## Reproduction

```bash
python explore.py && python tone_tests.py
```

It takes about 3 GB of memory and two minutes. Prepared data are cached in `data/`: after changing the preparation part of `tone_tests.py`,
delete `tone_cache.pkl`. A single test can be run separately, for example `python tone_tests.py aging`.
