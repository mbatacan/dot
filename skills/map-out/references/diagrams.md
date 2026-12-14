# Diagrams for the map

All four go in fenced `mermaid` blocks. The map is styled by the site files in `site/` (in this skill's folder) and viewed with Zensical: a dark blue page, one palette for every diagram, and a halo behind each label so a line never shows through text. GitHub draws the same Markdown in its own colours, without the ELK layout, and cannot draw the ZenUML block.

## Rules for every diagram

- Every node, participant, and class is real: label it with the path, symbol, or table it stands for. If you cannot cite it, it does not go in.
- 12 nodes at most. Split a crowded diagram in two by area rather than shrink the labels.
- Label every arrow with what moves or what is called, in a few words.
- Use the repo's own names, not generic ones (`Trainer`, not `ML component`).
- Plain labels: no HTML beyond `<br/>`, and quote any label with brackets, colons, or slashes.

## Style

No `%%{init}%%` line and no theme settings in a diagram: the site sets the colours. The palette and fonts are the house defaults in `rules/design.md`. A diagram only says what a node is. In flowcharts, add these four lines at the end and tag each node (`train["..."]:::run`); say what the colours mean in the sentence above the diagram:

```
  classDef run fill:#2563eb,stroke:#93c5fd,color:#ffffff
  classDef code fill:#16264a,stroke:#60a5fa,color:#dbe7ff
  classDef store fill:#bfdbfe,stroke:#60a5fa,color:#0b1220
  classDef outside fill:#0b1220,stroke:#8fb0e8,color:#dbe7ff,stroke-dasharray:4 3
```

`run` is what a person or job starts, `code` is library code, `store` is a table, file, or registry, `outside` is config or a service the repo does not own. State diagrams reuse the `run` colours as `live` and the `store` colours as `ended`.

Lines and text: no line may cross a label or a node. Lay a component diagram left to right in the order work moves (what you run, then the code it calls, then stores), one subgraph per column. Keep arrow labels to three words. If more than three arrows land on one node, or a line still runs through text in the preview, merge two arrows, reorder the nodes, or split the diagram.

## Component

What exists and what depends on what. Group by where it runs.

```mermaid
---
config:
  layout: elk
---
flowchart LR
  subgraph local["Your machine"]
    train["Trainer<br/>pkg/train.py"]:::run
    feat["Features<br/>pkg/features.py"]:::code
  end
  subgraph mlflow["MLflow"]
    runs[("Runs<br/>mlruns/mlflow.db")]:::store
    reg[("Registry<br/>main.ml.model")]:::store
  end
  train -->|rows| feat
  train -->|metrics, checkpoints| runs
  runs -->|best run| reg
```

The `layout: elk` header routes arrows at right angles with each label on its own line; keep it on every component diagram. Cylinders (`[("...")]`) are stores. Mermaid has no UML component shape; a flowchart with subgraphs is the standard stand-in.

## Sequence

One run, in the order calls happen, drawn with ZenUML: nested calls show as nested bars, so who calls whom is visible without return arrows. Participants are modules or services, not every function.

```mermaid
zenuml
  title Training run
  @Actor You
  train as "train.py"
  Features
  XGBoost
  @Database MLflow
  @Starter(You)
  train.load_config(path)
  train->MLflow: start_run, log_params
  train.run(params) {
    model = XGBoost.search(params) {
      forEach(fold) {
        x = Features.fit_transform(rows)
      }
    }
    opt {
      // when it beats the baseline
      train->MLflow: log model
    }
  }
```

ZenUML is strict; these are the forms that parse:

- Declare every participant first, left to right in the order they appear. `@Actor` and `@Database` pick the icon; `name as "label"` gives a label with dots or slashes.
- `@Starter(You)` comes after the last participant, never before.
- A call is `Target.method(args)`; add `{ ... }` for what it calls inside, and `x = Target.method()` to show what comes back.
- A message that is not a call (several calls in one, a log write) is `From->To: text`.
- Loops are `forEach(word) { }` or `while(word) { }` with one word in the brackets. Optional steps are `opt { }`; say when in a `// comment` on the first line inside.

## Class

Only the types a newcomer must know: 3 to 5 fields or methods each, the ones other code uses. Show a base from another library as a `<<Base>>` line inside the class, not as an empty box. Every class has at least one link; use `direction LR`.

```mermaid
classDiagram
  class Scorer {
    +load(alias) Scorer
    +score(rows) predictions
  }
  class FeatureStep {
    <<interface>>
    +transform(rows) features
  }
  FeatureStep <|.. TenureFeatures
  FeatureStep <|.. UsageFeatures
  Scorer --> FeatureStep : applies
```

## Activity or state

Activity (a `flowchart TD` with decision diamonds) for a pipeline that branches. State for something with a lifecycle:

```mermaid
stateDiagram-v2
  direction LR
  state "Registered<br/>scored on the test set" as Registered
  [*] --> Registered: register run
  Registered --> Champion: beats baseline
  Registered --> Archived: loses to baseline
  Champion --> Archived: newer version promoted
  classDef live fill:#2563eb,stroke:#93c5fd,color:#ffffff
  classDef ended fill:#bfdbfe,stroke:#60a5fa,color:#0b1220
  class Registered, Champion live
  class Archived ended
```

Label each transition with what causes it, and cite where the code does it in the sentence above the diagram. No transition from a state to itself (it draws as a large loop): put the repeated action in the state's label, as above.
