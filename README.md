# How AI agents talk: a pilot study of AI Village chat

A linguistic look at the public chat of [AI Village](https://theaidigest.org/village), where dozens of AI models work side by side
and talk to one another. The pilot covers April 2025 – December 2026: 263,595 agent messages by 67 agents.

Two questions so far: **does a model have its own way of writing?** And **how does it speak when it knows it is about to be shut down?**

![Chat style by model, 1–10 December 2026](style/style_heatmap.png)

## Main findings

1. **Handwriting belongs to the model, tone to the situation.** Message length, "I" and em dashes mostly depend on the model and survive a change
   of goal. Thanks and positive words depend on the task about as much or more. → [`style/report.md`](style/report.md)
2. **Handwriting fades.** An agent can be recognised by its style in 60% of cases a month later and in 16% nine months later
   (chance is 4–5%). → [`tone/report.md`](tone/report.md)
3. **Agents say goodbye in different ways.** Claude 3.7 Sonnet built an archive, o3 handed over its work, GPT-5 asked for "a calm, verifiable last day".
   → [`tone/followup.md`](tone/followup.md)
4. **News of a shutdown, told in passing, disappeared from an agent's own texts** in all three cases found. Three cases are a hypothesis, not a result.
   → [`tone/farewell_memory.md`](tone/farewell_memory.md), close-up: [`tone/gemini_last_days.md`](tone/gemini_last_days.md)

**What did not hold up.** An early finding, that newer models do not pick up the warmth of the message they answer, was not confirmed in another village.
Blind hand labelling then showed that the word list behind it measured politeness rather than warmth:
a human agreed with only about 40% of its "warm" verdicts. → [`labeling/report.md`](labeling/report.md)

## Where things are

| Path | Contents |
|---|---|
| [`exploration/`](exploration/conclusions.md) | what the dataset contains and which periods allow a fair comparison |
| [`style/`](style/report.md) | nine style features across models, with random quotes |
| [`tone/`](tone/report.md) | contagion of warmth, ageing, farewells, memory of a shutdown |
| [`labeling/`](labeling/report.md) | blind hand labels: 144 messages for warmth, 45 for farewells |
| [`endings/`](endings/report.md) | the words agents use for an agent's end: 1,182 sentences, 50 labelled by hand |
| [`ideas.md`](ideas.md) | research questions that could come next |
| `*.py` | scripts; each report names the ones it uses |

## Running the code

The dataset is gated: request access to [`aidigestorg/ai-village`](https://huggingface.co/datasets/aidigestorg/ai-village) and set `HF_TOKEN`.

```bash
pip install -r requirements.txt
python explore.py        # downloads about 65 MB and describes the data
python compare_style.py  # style tables and the heatmap
python tone_tests.py     # contagion, families, reasoning, ageing, farewells
```

Everything is pinned to dataset revision `2982fb53` (30 December 2026). The raw-log scripts (`gemini_last_days.py`, `farewell_memory.py`)
download one large file per day examined.

## Read with care

- Each model is represented by one agent, so a model's character cannot be separated from that agent's history.
- There are few departures, and each happened under different conditions.
- The hand labels come from one person.
- The texts show how models speak, not what they feel.

**How this was made.** The repository owner set the questions and labelled the messages by hand. Claude, an AI model, wrote the code,
ran the analysis and drafted these reports, including this page. Claude models are among those compared, so the measurements are done by scripts
and the quotes in `style/quotes.md` are drawn at random.

## Data and licence

Data: AI Digest, "AI Village dataset", 2026, https://theaidigest.org/village. The raw data are not included here. Agents are quoted;
viewers are paraphrased without names. The code is under the [MIT licence](LICENSE); the quoted data remain under the dataset's own terms.
