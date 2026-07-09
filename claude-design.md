# Claude Design Brief — Fact-Checking Agents UI

> Paste this file into Claude Design (or any UI-generation prompt) to produce a
> minimal, trustworthy interface for the multi-agent fact-checking system.
> It describes **what to build** and **how it should look and feel** — the
> backend already exists (LangGraph pipeline + MCP tool server).

---

## 1. Product in one sentence

A user pastes a statement (a single claim or a paragraph of mixed claims), and the
system extracts each atomic factual claim, verifies it against fact-check datasets,
a knowledge graph, and the web, then returns a clear verdict and an
evidence-backed **EDMO article** for each claim.

## 2. Who uses it & what they need

| Persona | Goal | What the UI must give them |
|---------|------|----------------------------|
| **Journalist / editor** | Quickly vet a quote or paragraph before publishing | Fast verdict, citable sources, copy-ready article |
| **Researcher / analyst** | Understand *why* a claim is true/false | Full evidence trail, similarity scores, dataset provenance |
| **Casual user** | "Is this true?" | One clear badge and a plain-language summary |

Design for the casual user by default; let the others **progressively disclose**
depth on demand. Never force the evidence trail on someone who just wants the verdict.

## 3. Design principles

1. **Verdict first, evidence on demand.** The answer (TRUE / FALSE / UNVERIFIABLE)
   is the largest, most immediate element. Everything else expands beneath it.
2. **Trust through transparency.** Every verdict shows its sources, the datasets it
   matched, and the pipeline steps it took. No black boxes.
3. **Minimal, calm, editorial.** Lots of whitespace, one accent color, restrained
   type. It should feel like a serious newsroom tool, not a flashy dashboard.
4. **Show the machine thinking.** The pipeline is multi-stage and can take time —
   surface live progress so waiting feels intentional, not broken.
5. **One primary action per screen.** Submit a claim. Read a result. Nothing competes.

## 4. Core user flow

```
  Landing / Input                 Processing                 Results
 ┌────────────────┐   submit    ┌──────────────┐   stream   ┌────────────────────┐
 │  Big textarea  │ ─────────▶  │ Pipeline     │ ─────────▶ │ Claim cards, each   │
 │  "Check a      │             │ progress     │            │ with verdict badge  │
 │   claim…"      │             │ (per claim)  │            │ + expandable article│
 └────────────────┘             └──────────────┘            └────────────────────┘
```

Because one input can contain **multiple claims**, the result view is a **list of
claim cards**, not a single answer.

## 5. Screens & layout

### 5.1 Input screen (landing)
- Centered, single-column, max width ~720px.
- Headline: *"Check a claim."* Subtext: *"Paste a statement or a paragraph. We'll
  break it into individual claims and verify each one."*
- Large auto-growing **textarea** with placeholder:
  *"e.g. The Eiffel Tower is located in Berlin and was built in 1889."*
- Primary button: **Fact-check** (disabled until there's text).
- Small helper row under the button: an example chip or two the user can click to
  prefill (helps first-timers understand it accepts messy paragraphs).

### 5.2 Processing / pipeline view
The backend runs a real multi-stage graph. Mirror it as a **horizontal stepper**
so the user sees where each claim is:

```
 Extract claims → Search fact-checks (RQ1) → [Reformulate] → Verify (RQ2) → Write article
```

- Show the **orchestrator** first ("Found 2 claims"), then render a stepper per claim.
- Each step has three states: **pending** (grey), **active** (accent + subtle
  pulse), **done** (check). The optional *Reformulate* step only lights up if RQ1
  found nothing — otherwise render it dimmed/skipped, which teaches the user how the
  system reasons.
- Stream partial results in as they finish rather than blocking on the whole batch.

### 5.3 Results view — the claim card (the heart of the product)

Each verified claim is one card:

**Collapsed (default):**
- **Verdict badge** — large, color-coded (see §7). TRUE / FALSE / UNVERIFIABLE.
- The **claim text** being judged.
- One-line **summary** (from the EDMO article's `summary`).
- A row of **source domain chips** (favicons + hostname) and a small
  *"Matched N fact-checks"* pill.
- A **chevron** to expand.

**Expanded (progressive disclosure) — the EDMO article + evidence:**
- **Title** (`EDMOArticle.title`)
- **Summary** (`EDMOArticle.summary`)
- **Analysis** (`EDMOArticle.analysis`) — the main body, readable prose.
- **Conclusion** (`EDMOArticle.conclusion`) — visually set apart (left accent border / callout).
- **Sources** — numbered list of links (`RQ2Verdict.sources`), each opening in a new tab.
- **Evidence from datasets** — collapsible table of the RQ1 matches:
  | Matched claim | Verdict | Dataset | Similarity | Addresses claim? |
  Each row = one `FactCheckAnnotation` (source_dataset ∈ ClaimReview / EDMO / FEVER;
  similarity shown as a small bar or %; `addresses_claim` as a check/dash with the
  `justification` on hover/expand).
- Utility actions: **Copy article**, **Share / permalink**, **Report incorrect**.

## 6. Feature list

**MVP (build first):**
- [ ] Claim input with multi-claim paragraph support
- [ ] Live pipeline stepper (orchestrator → RQ1 → [reformulate] → RQ2 → formatter)
- [ ] Per-claim result cards with color-coded verdict badges
- [ ] Expandable EDMO article (title / summary / analysis / conclusion)
- [ ] Source chips + clickable source list
- [ ] Dataset-evidence table (RQ1 annotations with similarity + provenance)
- [ ] Empty, loading, and error states
- [ ] Copy-to-clipboard for an article
- [ ] Light **and** dark theme

**Nice-to-have (phase 2):**
- [ ] History / recent checks (local, no account needed)
- [ ] Confidence meter derived from similarity scores + verdict agreement
- [ ] "Knowledge graph" mini-panel showing entity relations used in RQ2
- [ ] Shareable permalink per result
- [ ] Filter/sort claim cards by verdict
- [ ] Streaming token view of the analysis being written

## 7. Verdict color system

Color carries meaning here, so it must be unambiguous and accessible (never rely on
hue alone — pair every badge with a label + icon).

| Verdict | Meaning | Accent | Icon |
|---------|---------|--------|------|
| **TRUE** | Supported by evidence | Green `#16A34A` | ✓ check-circle |
| **FALSE** | Contradicted by evidence | Red `#DC2626` | ✕ x-circle |
| **UNVERIFIABLE** | Not enough evidence | Amber/Grey `#D97706` | — minus-circle |

Keep these as the *only* saturated colors in the product. Everything else is neutral.

## 8. Visual language

- **Type:** One clean sans for UI (Inter / system-ui); a readable serif *optional*
  for the article body to reinforce the "editorial" feel. Generous line-height (1.6)
  in article prose.
- **Palette:** Neutral greys for structure (background, cards, borders), a single
  restrained brand accent (a deep blue, e.g. `#2563EB`) for interactive elements,
  and the three verdict colors reserved strictly for verdicts.
- **Surfaces:** Cards with soft radius (12–16px), 1px hairline borders, very subtle
  shadow — no heavy drop shadows or gradients.
- **Spacing:** Roomy. 8px base grid. Let content breathe.
- **Motion:** Purposeful and quick (150–250ms). Stepper pulse while active,
  smooth height animation on card expand. No decorative animation.
- **Iconography:** Simple line icons (Lucide-style), consistent stroke weight.

## 9. States to design (don't skip these)

- **Empty:** Landing with the input and example chips.
- **Loading:** Pipeline stepper per claim; skeleton cards streaming in.
- **Partial:** Some claims done, others still processing — show finished cards
  immediately.
- **Skipped step:** Reformulator dimmed when RQ1 succeeded (explain on hover).
- **No dataset match but web-verified:** Card still renders; evidence table shows
  "No dataset matches — verified via web + knowledge graph."
- **Unverifiable:** Amber badge, honest copy ("We couldn't find enough evidence"),
  still show whatever sources were consulted.
- **Error:** MCP server unreachable / model error — friendly message with a
  **Retry**, never a raw stack trace.

## 10. Data contract (map UI ↔ backend models)

The UI should be generated against these existing shapes so it drops onto the real
pipeline with minimal glue:

```ts
// Orchestrator output: raw input → list of atomic claims (string[])

// Per claim, the graph returns:
type ClaimResult = {
  claim: string;
  rq1_results: FactCheckAnnotation[];   // dataset matches (may be empty)
  rq2_results: RQ2Verdict;              // verdict + explanation + sources
  formatter_results: EDMOArticle;       // the article shown on expand
  reformulator_claims?: string[];       // present only if RQ1 found nothing
};

type FactCheckAnnotation = {
  claim: string;
  verdict: string;
  similarity_score: number;             // 0..1  → render as % / bar
  source_dataset: string;               // "ClaimReview" | "EDMO" | "FEVER"
  url?: string;
  addresses_claim: boolean;             // check / dash
  justification: string;                // tooltip / expandable
};

type RQ2Verdict = {
  verdict: "TRUE" | "FALSE" | "UNVERIFIABLE";  // drives the badge & color
  explanation: string;
  sources: string[];                    // URLs → source chips + list
};

type EDMOArticle = {
  title: string;
  summary: string;                      // collapsed card one-liner
  analysis: string;                     // expanded body
  conclusion: string;                   // callout
};
```

**Suggested API surface** for the frontend (thin wrapper over `src/main.py`):
`POST /check { input: string }` → streams, per claim,
`{ stage, claim, partial? , result? }` events so the stepper and cards can update live.

## 11. Accessibility & responsiveness

- WCAG AA contrast for text and badges; verdict never communicated by color alone.
- Full keyboard flow: submit with ⌘/Ctrl+Enter, expand cards with Enter/Space,
  visible focus rings.
- Screen-reader labels on badges ("Verdict: False") and on the pipeline stepper.
- Responsive: single column on mobile; cards stack; stepper collapses to a vertical
  list. Textarea and buttons stay comfortably tappable.

## 12. What "done" looks like

A first-time user pastes a messy paragraph, watches it get split into claims and
verified step by step, and lands on a tidy stack of color-coded cards — each one
answering "is this true?" in a second, and, for anyone who wants it, opening into a
sourced, copy-ready article. Minimal, honest, and fast.
