# Acceptance evidence · 31 December 2026

Checked against the four pages of *Efficient Small Language Models for Intelligent Software Engineering, Testing and DevOps*. Verified means observed on the named inputs and environment. Partial indicates the specific remaining gap. Live measurements and earlier failures are separate. Subset counts overlap.

|Page|Requirement|Verdict|Implementation and evidence|
|---|---|---|---|
|1|Low-resource assistant and research question|Verified|[Report](../README.md), [application](../frontend/src/pages/Verification/index.tsx), [study](../evaluation/results/summary.json)|
|1|Qwen, Phi, another SLM and larger general model on generation, completion, detection, explanation, refactoring and test generation|Verified|[Held-out tasks](../evaluation/tasks.py), [model results](../evaluation/results/tables.md), 18 draws per full condition|
|1|Unsloth and efficient specialization|Verified|[Team cards and checkpoints](../handoff/provenance.json), [DevOps training](../handoff/STATUS_devops_agent.md), [active T2 layers](../evaluation/results/team.jsonl), [new QLoRA training](../evaluation/results/training.json)|
|1|Quantization, cache, attention, batching, context, prompts and tokens|Verified|[Runner](../evaluation/study.py), [precision](../evaluation/results/4.jsonl), [runtime and prompt variants](../evaluation/results/16.jsonl)|
|1|Maintainability, complexity, standards, debt, vulnerabilities and static tools|Verified|[Rules](../backend/agents/workspace.py), [Semgrep](evidence/repository.json), [SonarQube scan](evidence/sonar.json), [tests](../backend/tests/test_workspace.py)|
|1|Existing tests, generated unit, integration, API and regression tests, failure and coverage|Verified|[Fixture](../examples/postage/), [generation and measurement](../backend/security/verification.py), [results](evidence/workflow.json)|
|1|Bug suggestions and repair verification|Verified|[Contract and repair](../backend/security/verification.py), [before and after](evidence/workflow.json). Only the exact fixture has an automatic isolated repair.|
|1|LangGraph roles, connected and independent runs|Verified|[Graph](../backend/agents/workspace.py), [analysis](evidence/analysis.json), [review with prior ID](evidence/review.json), [seven linked roles](evidence/individual.json), [full run](evidence/workflow.json)|
|1|Controlled MCP access to repositories, docs, issues, history, tests and preview|Verified|[Scoped tools](../backend/mcp/workspace.py), [workflow audit](evidence/workflow.json), [official GitHub MCP](https://github.com/mohamediliasskaddar/DevMind/actions/runs/53009216474/job/164134525196)|
|2|GitHub, review, tests, quality, documentation and deployment guidance|Verified|[Hosted CI](https://github.com/mohamediliasskaddar/DevMind/actions/runs/53009216554), [targeted review](https://github.com/mohamediliasskaddar/DevMind/actions/runs/53009216474), [three gates](evidence/ci.json), [approved dry run](evidence/workflow.json)|
|2|LLMOps, versions, prompts, tokens, timings, evaluation and trajectory|Verified|[Attempt log code](../backend/security/lab_client.py), [stored trace and checks](evidence/workflow.json), [failed calls](evidence/initial.json), [UI measurements](../frontend/public/study.json)|
|2|React and FastAPI, ownership, progress, history, export and cancellation|Verified|[API](../backend/app/routers/runs.py), [browser script](../scripts/browser_check.py), [lifecycle](evidence/lifecycle.json), [restart checks](evidence/verification.md)|
|2|Direct and indirect prompt injection, jailbreaks and leakage|Verified|[Controls and test outcomes](../README.md#security-evaluation), [focused fixtures](../backend/tests/test_workspace.py)|
|2|Unsafe generation, excessive MCP permissions, repository poisoning and unsafe output|Verified|[Isolation tests](../backend/tests/test_workspace.py), [adapter installer tests](../backend/tests/test_fetch_adapters.py), [sandbox](../backend/security/sandbox/)|
|2|Excessive autonomy, least privilege, human approval and audit|Verified|[Decision binding](../backend/security/approval.py), [rejected run](evidence/rejection.json), [pause and rejection counters](evidence/decision.json), [approved run](evidence/workflow.json)|
|2–3|Reproducible benchmark and machine-readable observations|Verified|[One entry point](../evaluation/reproduce.py), [raw data](../evaluation/results/), [independent regrade](evidence/verification.md)|
|3|Correctness, pass@k, test pass rate, coverage, detection precision, recall, F1, quality, vulnerability, compile, execution and error|Verified|[Scorer](../evaluation/score.py), [grades](../evaluation/results/grades.json), [tables](../evaluation/results/tables.md). Task error and [unsupported path rate](../README.md#what-happened-in-the-application) have separate denominators.|
|3|Latency, TTFT, throughput, CPU and GPU memory, input and output, cost, measurable energy|Verified|[Instrumented results](../evaluation/results/tables.md), [measurement boundaries](../README.md#experimental-protocol). Ten calls too short for energy integration.|
|3|All five controlled comparisons|Verified|[Matched results](../README.md#controlled-comparisons). Agent comparison measures a two-role reviewer and developer. NF4 is the tested 4-bit format.|
|3|Repository to monitoring and audit|Verified|[Walkthrough](demo/DevMind-5min.mp4), [workflow evidence](evidence/workflow.json), [public repository](evidence/repository.json)|
|4|GitHub and complete Markdown report|Verified|[Public repository](https://github.com/mohamediliasskaddar/DevMind), [root report](../README.md)|
|4|Five students per team|Verified|The [team roster](../README.md#team-and-scope) lists the five confirmed names.|
|4|Playable demonstration of at most five minutes|Verified|[Demo with French narration](demo/DevMind-5min.mp4), [Transcript](demo/lecture-fr-5min.pdf), [run and test output](evidence/demo-5min.json), [playback checks](evidence/verification.md)|
|4|1 January 2027 deadline|Verified for repository delivery|Branch publication recorded on 31 December 2026. No university portal receipt is claimed.|

## Additional project controls

|Request|Verdict|Evidence|
|---|---|---|
|Select a local folder and confirm files|Verified|[Browser exercise](../scripts/browser_tasks.py), [validation and isolation tests](../backend/tests/test_local_tasks.py)|
|Choose among ten independent tasks with parameters|Verified|[Catalog](../frontend/src/pages/Projects/AdapterTasks.tsx), [live routes](evidence/adapter-tasks.json)|
|Persist and reopen each analysis|Verified|[Restart comparison](../scripts/live_tasks.py), [observations](evidence/adapter-tasks.json)|
|Display structured proposals visually|Verified|[Result renderer](../frontend/src/components/ResultView.tsx), [browser check](../scripts/browser_tasks.py)|
|Keep the full pipeline optional|Verified|[One-call tasks](../backend/agents/adapter_tasks.py), [multi-agent demonstration](demo/DevMind-5min.mp4)|

## Supplementary reproducibility limit

**Independent replication of all historical team runs remains partial.** The assignment calls for efficient fine-tuning and a reproducible benchmark. The [new training run](../evaluation/train.py) and [study](../evaluation/reproduce.py) cover those requirements. For the earlier work, [eight checkpoint hashes and losses](../handoff/provenance.json) and the [public evaluation notebook and T3 rescoring](evidence/kaggle.json) are verified. Complete original training sets and private training notebooks remain unavailable. The historical runs cannot be recreated end to end from these artifacts alone.
