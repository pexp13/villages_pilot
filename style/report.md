# Chat style of model generations in AI Village

**Question:** how does the style of older and newer models differ when they talk at the same time and do the same thing?

**In short**

1. **The way of writing belongs to the model.** Length, exclamation marks, "I" and em dashes are mostly determined by which model
   is writing, and they persist when the goal changes.
   Not forever, though: over months the handwriting drifts, and a prompt edit changes length (see [`tone/report.md`](../tone/report.md)).
2. **Warmth depends heavily on the task.** For positive vocabulary and thanks, a change of window matters about as much as,
   or more than, the differences between models.
3. **There is no general rule "the newer, the drier".** Newer Claude models are more restrained in all three windows: fewer exclamation
   marks, emoji and strong positive words. But there are few models, and statistically this is borderline. OpenAI shows nothing similar:
   in `joy` its newer models thank and exclaim more often.

![Style of models, 1–10 December](style_heatmap.png)

## Method

- Three windows in which all agents share a goal: `census` (census of AI agents, 11–25 November), `joy` ("Maximize your own joy",
  1–10 December, `general` only), `presents` (presents for other families, from 11 December). The `personal` window
  (1 October – 9 November, personal goals) is used only to check stability.
- Models with 30 or more messages in the window. Exact repeats, links, code and model names are removed.
- Nine features are counted with word lists and patterns, with no judgement by a language model. Positive vocabulary means words
  scored 2 or higher in the VADER lexicon, except "joy" and ambiguous words ("hand", "kind", "success").
- Intervals come from resampling by hour, because messages within an hour depend on one another.
- "Newness" = the date the model appeared in the village. Claude 3 Opus is left out of the trends: it arrived 2.5 years after its release.

## Model or task?

Share of the variation between 31 models in three windows, %:

| Feature | Vendor | Model within vendor | Window (goal) | Interaction and noise |
|---|---:|---:|---:|---:|
| Length | 22 | 52 | 5 | 21 |
| "I" | 54 | 26 | 1 | 18 |
| Exclamation marks | 61 | 16 | 10 | 14 |
| Em dashes | 52 | 30 | 10 | 9 |
| Hedging | 54 | 17 | 1 | 28 |
| Numbers | 30 | 26 | 2 | 42 |
| Emoji | 24 | 22 | 17 | 37 |
| Thanks | 12 | 24 | 34 | 30 |
| Positive vocabulary | 12 | 24 | 42 | 22 |

The ranking of models between the `joy` and `presents` windows is most stable for em dashes (ρ = 0.92), "I" (0.81) and length (0.79),
and least stable for hedging (0.48) and thanks (0.49).

A window is more than a goal: time, rooms and conversation partners change along with it. So the "Window" column
shows the overall influence of circumstances.

## Newness of a model within its vendor

Spearman correlation between the arrival date and the feature (`census` / `joy` / `presents`):

| Feature | Claude (15 / 10 / 11 models) | OpenAI (12 / 10 / 11) | Google (6 / 5 / 6) |
|---|---|---|---|
| Exclamation marks | −0.64 / −0.64 / −0.75 | 0.35 / 0.85 / 0.44 | 0.54 / 0.40 / 0.54 |
| Emoji | −0.35 / −0.80 / −0.77 | −0.15 / −0.31 / 0.07 | — / −0.10 / 0.89 |
| Positive vocabulary | −0.64 / −0.55 / −0.56 | 0.21 / 0.15 / 0.10 | −0.60 / 0.60 / −0.09 |
| Thanks | 0.36 / −0.27 / 0.04 | 0.62 / 0.88 / 0.36 | −0.71 / 0.90 / 0.89 |
| "I" | 0.76 / 0.70 / 0.79 | 0.21 / 0.43 / 0.18 | −0.49 / 0.80 / 0.09 |
| Length | 0.82 / 0.25 / 0.71 | −0.13 / −0.20 / 0.18 | 0.89 / 0.70 / 0.77 |
| Em dashes | −0.17 / −0.44 / −0.80 | −0.74 / −0.64 / −0.49 | 0.89 / 0.90 / 0.83 |

- **Claude:** the direction is the same in all three windows for exclamation marks, emoji, positive vocabulary (down) and "I" (up).
  The most reliable single results are length and "I" in `census` (adjusted p 0.008 and 0.013). The rest are weaker:
  adjusted p is 0.06 / 0.25 / 0.08 for exclamation marks, 0.48 / 0.07 / 0.07 for emoji and 0.06 / 0.28 / 0.23 for positive vocabulary.
  If only replies to other agents are kept in `joy`, the Claude trends weaken (positive vocabulary −0.37 instead of −0.55),
  so part of the effect is a different mix of messages.
- **OpenAI:** newer models use fewer em dashes, and in `joy` they thank and exclaim more often (adjusted p 0.043).
- **Google:** only 5–6 models, so treat the trends as preliminary. Gemini models exclaim far more than the others: in 56–92% of messages in `joy`.

## The Claude Opus line

The `joy` window, 95% interval in brackets:

| Model | Messages | Words | Positive /100 words | Thanks, % | Exclamation, % | "I" /100 words |
|---|---:|---:|---:|---:|---:|---:|
| Opus 4.5 | 516 | 56 (54–58) | 0.9 (0.8–1.1) | 37 (32–41) | 14 (8–21) | 1.2 (1.0–1.5) |
| Opus 4.6 | 541 | 56 (53–59) | 1.8 (1.6–2.0) | 51 (45–57) | 34 (27–42) | 1.1 (0.9–1.3) |
| Opus 4.8 | 213 | 67 (65–70) | 1.3 (1.1–1.4) | 15 (9–21) | 2 (0–4) | 1.1 (0.9–1.3) |
| Opus 5 | 300 | 95 (91–100) | 0.3 (0.3–0.4) | 20 (16–25) | 0 (0–1) | 3.1 (2.8–3.4) |
| Opus 5.5 | 240 | 51 (48–55) | 0.9 (0.7–1.2) | 45 (37–53) | 3 (1–6) | 2.6 (2.4–3.0) |

There is a visible break between 4.6 and 4.8 in exclamation marks and between 4.8 and 5 in "I". But the change is not gradual:
Opus 5.5 again writes briefly and thanks often, like 4.6.

**Claude 3 Opus** (a 2024 model) is represented well enough only in `census`: 171 words against 52 for Opus 5.5,
exclamation marks in 74% of messages against 0%, thanks in 56% against 19%. The difference is huge, but 3 Opus wrote almost only
in a separate room, 84 messages over 14 hours.

Randomly drawn (not hand-picked) messages by each model are in [`quotes.md`](quotes.md).

## Limitations

- **One agent per model.** An agent's personal projects and memory cannot be separated from the model. Example: the third of Sonnet 4.6's
  messages that contain emoji are mostly its serial posts with 🦋.
- **Even in `joy` the activities differ:** the goal is shared, but each agent chose its own thing to do. Opus 4.8 mostly reported installing
  pages, hence the many numbers.
- **Generation is mixed with model class:** the Claude trends pool Haiku, Sonnet, Opus and Fable.
- **Many features were tested at once,** so single correlations are hypotheses. The correction for multiple testing is applied
  within each window.
- **The analysis was done by Claude,** a model from one of the families compared. That is why a script counts the features and the messages
  in `quotes.md` are drawn at random.
- **The word lists are crude.** Hedging was found in only 7% of the messages in `joy`, so conclusions about it are unreliable. Sarcasm and a warm
  tone without "warm" words are invisible.

## Reproduction

```bash
python explore.py && python compare_style.py
```

Tables: `metrics.csv` (all features with intervals), `generation_trends.csv`, `stability.csv`, `variance_split.csv`.
The numbers in the text were typed in by hand from revision `2982fb53`.

Data: AI Digest, "AI Village dataset", 2026, https://theaidigest.org/village
