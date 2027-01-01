# DevMind · Efficient SLMs for Intelligent Software Engineering, Testing and DevOps
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-Strict-3178C6?logo=typescript&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=0B1F33)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent%20Orchestration-1C3C3C)
![Ollama](https://img.shields.io/badge/Ollama-Local%20SLMs-000000)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-Events-DC382D?logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![DevOps](https://img.shields.io/badge/DevOps-CI%2FCD%20%26%20Sandbox-0A0A0A)

**Built with Qwen** · LSI 2026 · Experimental report and submission · 31 December 2026

**[Démonstration en français · 5 min · MP4 avec narration](https://raw.githubusercontent.com/mohamediliasskaddar/DevMind/main/docs/demo/DevMind-5min.mp4)** · [Fichier sur GitHub](docs/demo/DevMind-5min.mp4) · [Transcription PDF](docs/demo/lecture-fr-5min.pdf) · [Texte horodaté](docs/demo/lecture-fr-5min.md)

**[SLM architecture & fine-tuning report (Qwen2.5-Coder-3B-Instruct · Multi-LoRA)](docs/slm-finetuning-report.md)**

[Assignment checklist](docs/acceptance.md) · [All measured tables](evaluation/results/tables.md) · [Run evidence](docs/evidence/) · [SLM fine-tuning report](docs/slm-finetuning-report.md)

## Can a small model help on one laptop?

**Yes, for bounded tasks with executable checks.** In two draws on each of three short Python problems, Qwen Coder 0.5B in FP16 passed all six sets of assertions. It missed every positive defect label. The team's 3B test adapter produced two useful test modules in four draws, up from zero with the same backbone alone. An additional 0.5B training experiment improved recall by predicting a defect every time. These mixed results make a case for supervised assistance.

The lowest measured peak GPU footprint for the nine-task suite was 816 MiB with 4-bit NF4. Its overall score was 44.4%, compared with 61.1% in FP16 and 66.7% for a general 7B model. The larger model ran faster on a different inference stack. The evidence supports a memory advantage. It does not establish a general latency, energy, cost or accuracy advantage.

![Actual recorded run showing the original gate, coverage and the isolated preview](docs/demo/workflow.png)

### Team and scope

The five students on the DevMind team are

- Badr Berqia
- Mohamed Iliass Kaddar
- Imane Chikh
- Mehdi Laghrissi
- Bahaddou Douaa

This submission combines the team's earlier implementation and model handoffs with AI-assisted integration, testing, experimental work, reporting and video production. The [verification record](docs/evidence/verification.md) identifies the tested revisions and distinguishes the earlier results from the new measurements.

## Installation and first run

Use a Linux checkout, including inside WSL2, with Python 3.12 and venv, Node 22.12+ or 24, npm, Git, Docker Engine with Compose v2, Ollama, hadolint and an NVIDIA driver compatible with the chosen Torch build. Allow space for model downloads. Keep services on loopback. Run from the repository root. The active React entry is [frontend/src/main.tsx](frontend/src/main.tsx).

~~~bash
git clone https://github.com/mohamediliasskaddar/DevMind.git
cd DevMind
bash scripts/setup.sh --gpu --check
export TORCH_INDEX_URL=https://download.pytorch.org/whl/cu118
export TORCH_VERSION=2.7.1+cu118
bash scripts/setup.sh --gpu
.venv/bin/python scripts/fetch_adapters.py --verify
~~~

[Setup](scripts/setup.sh) installs both dependency sets, builds the sandbox and Semgrep images, starts PostgreSQL and Redis and prepares the Ollama models. It creates local secrets when configuration is absent. Check existing settings against [.env.example](.env.example). The host API needs access to Docker. The containerized API deliberately receives no host Docker socket. Never expose a Docker-enabled development host to the internet.

Open three terminals at the repository root. Use a single model worker. The first request also fetches the backbone and the CPU input classifier unless cached.

~~~bash
# 1 · authenticated application API
SLM_URL=http://127.0.0.1:8011 .venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
# 2 · React dashboard
npm --prefix frontend run dev -- --host localhost --strictPort
# 3 · local lab, model service and lab UI
MOCK_SLM=0 SLM_OUTPUT_LIMIT=320 .venv/bin/python -m backend.demo
~~~

1. Register at [localhost:5173](http://localhost:5173). Choose **Local sample** for the [postage fixture](examples/postage/). For a separate public project, use [pypa/sampleproject](https://github.com/pypa/sampleproject).
2. For the optional workflow demonstration, open [Repository verification](http://localhost:5173/verification). Choose the project, all seven agents and fine-tuned T2. Leave the isolated preview request enabled. Run the workflow. Inspect the trace and the coverage panels. The original shipping defect should block release.
3. Reject or approve the compile-only preview. Reopen the run, export Markdown, expand the evidence and inspect LLMOps. For a separate run choose Analysis, then Review and select the analysis ID. Cancel an active run to stop subsequent steps.
4. The [standalone lab](http://127.0.0.1:5174/adapter-lab) keeps its own local project store. Both interfaces use the model service. The authenticated verification page owns cross-agent history, security decisions and the downloadable report. The older AI Agents flow uses Ollama. The evaluation page reads the published study.

Without a GPU, use `bash scripts/setup.sh --mock --lab-only` and `MOCK_SLM=1 .venv/bin/python -m backend.demo` solely for a simulated lab walkthrough. The verification graph refuses simulated inference. For a separate local Ollama instance use `OLLAMA_HOST=127.0.0.1:11435 ollama serve` and set `OLLAMA_BASE_URL=http://127.0.0.1:11435` on the API and benchmark clients. On this machine CUDA discovery in the default Ollama service failed. Starting the secondary service with `CUDA_VISIBLE_DEVICES=-1` allowed Vulkan inference.

### Local folders and independent adapter tasks

Open **Projects → Connect Repository → Browse folders** and select a directory. Review the list, uncheck private files and choose **Import project**. The browser sends the checked UTF-8 files and relative paths to the authenticated API. The database stores a snapshot under the project, so edits on disk require another import. Deleting the project removes its snapshot and runs. Keep the server and its database private. Credential detection is a precaution and can miss secrets.

The picker accepts Python, JS/JSX, TS/TSX, Java, Go, Ruby and PHP source. It skips hidden, dependency and build folders. Limits are 64 files, 64 KiB per file and 256 KiB in total. For larger folders choose a subset. Public GitHub task snapshots select up to eight small files at a pinned commit, with a 32,000-byte total. The default language is Python. A JUnit task selects Java. File-specific analysis can also select Java or JavaScript by path. The full verification workflow uses Python for test execution.

Choose one of these ten tasks from the project page. **Run task** invokes one adapter and records a proposal. No previous run, approval or pipeline is needed. **Agent workflow** remains available for the coordinated demonstration, real pytest execution, measurements and gated preview.

|Task|Inputs|Result|
|---|---|---|
|Stage 1 · Architecture|File list, top-level Python definitions and optional context|Languages, frameworks and entry points|
|Stage 2 · Dependency review|Source file and optional candidates|Dependencies, dead code and patterns|
|Stage 3 · Alert review|Source file and alert|Assessment, patch and risk|
|Stage 4 · API documentation|Endpoint file and optional types|Verb, path, parameters and responses|
|T1 · Test plan|Source, framework and optional requirements|Scenarios and expected behaviour|
|T2 · Unit tests|Source, framework and optional scenarios|Test module from the fine-tuned `t2_ft` route|
|T2 v4 · Contextual tests|Source, framework and related code|Alternative test module|
|T3 · Failure diagnosis|Python source, test and traceback|Diagnosis and proposed correction|
|T4 · Coverage gaps|Source, framework and existing tests|Additional test cases|
|DevOps v1|CI requirements, job log or Dockerfile with findings|Workflow, failure classification or suggested repair|

File tasks use the first 4,000 source characters. T1, T2, T2 v4 and T4 offer pytest and JUnit 4/5. Task history reopens persisted results. The API stores the input options and validated output in the owning analysis run, alongside the revision, model trace and any errors. Invalid responses retain a failure record. The project pages render labeled fields, lists, patches and copyable code. JSON remains available to API clients.

[Live task evidence](docs/evidence/adapter-tasks.json) records ten accepted single-adapter runs on one three-file snapshot plus the two initial format failures on stages 2 and 4. Explicit output fields in the prompts resolved both failures on retest. The stored responses matched after restarting the API. Schema acceptance measures structure only. Stage 1 inferred Django despite a FastAPI import and stage 2 proposed removing an unobserved dependency. Follow-up runs produced source warnings for both. T2 also proposed an import from an absent `src` package. Generated code in this path was never applied or executed.

To reproduce on the local services at ports 8009 and 5179, run `python -m scripts.live_tasks` and then `python -m scripts.live_tasks verify` after restarting the API. The driver creates a disposable local account and keeps credentials and responses in the ignored `.devmind/live-tasks/` directory. Use `python scripts/browser_tasks.py` with Playwright Chromium to exercise directory selection, exclusions, the ten controls, one live diagnosis, reload and mobile width. The [current demonstration](docs/demo/DevMind-5min.mp4) shows both the independent task picker and the optional workflow.

## System design

The React client talks to FastAPI. Account ownership restricts project, run, trace and approval access. SQLAlchemy stores the run, step records, approvals and redacted audit events. Redis carries progress events. Verification also polls persisted state, so a reload can recover a completed run. The local lab has a separate SQLite history. Neither service needs a cloud model API.

~~~text
Browser → project and run API → owner check → immutable input selection
   ↓                                          ↓
history, export ← SQL records ← LangGraph → scoped MCP tools
                                   ↓         ↳ GitHub, README, issues, history
                            local model      ↳ Semgrep, pytest, offline compile
                                   ↓
                         typed or screened result → approval → isolated preview
~~~

[The graph](backend/agents/workspace.py) orders seven roles after ingestion. Single-agent requests reuse the same nodes and may select stored inputs. A run records the source revision, hash of the selected files, context hashes and any prior run IDs. A stale selection fails. The issue list is a retrieval-time observation, unlike the README pinned to the commit. The [public snapshot reader](backend/app/adapter_sources.py) selects up to eight UTF-8 Python files, each at most 16,000 bytes, up to 32,000 bytes total. Results describe this sample. A large repository may need a separate build environment.

|Role|Inputs and outputs|
|---|---|
|Analysis|AST complexity, style and debt evidence plus Semgrep MCP rules. The stage1 adapter describes architecture. A malformed model response leaves the tool results intact.|
|Review|The base 3B model receives selected code and bounded context. Its plain-language suggestions require checking against source.|
|Test generation|Run existing pytest tests first, request T2 base or T2 LoRA, validate syntax and assertions, then rerun with generated cases. A failed output contract can trigger one more generation.|
|Debugging|Focus T3 on the first failing test and traceback. Its schema only represents test and environment defects. A separate deterministic repair is available for the exact postage fixture.|
|Quality|A high or critical finding or failing suite blocks the gate. Passing tests and an available Semgrep scan are required for a pass. Otherwise the gate is unavailable.|
|Documentation|Base model drafts usage notes from source and summarized findings. Keep the draft separate from maintained documentation.|
|DevOps|The v1 adapter proposes a workflow or diagnoses a CI failure. A release preview needs a separate decision and only compiles the original snapshot offline.|

The [MCP server](backend/mcp/workspace.py) binds one permitted operation to one invocation. Ingestion reads snapshots, selected history through an owner-scoped database callback, repository documentation and issue titles. Test generation and debugging can request the fixed pytest harness. Deployment can request only an approved preview. The model has no SQL, command or arbitrary URL interface. Additional clients support [GitHub](backend/mcp/github/), [Semgrep](backend/mcp/semgrep/) and [SonarQube](backend/mcp/sonarqube/). Sonar was validated separately using a disposable local instance. It is not silently included in the verification gate.

The AST score starts at one per function and adds one per if, loop, conditional expression, exception handler, Boolean expression and comprehension generator in its subtree. Scores above eight, missing public docstrings, lines over 100 characters and TODO or FIXME notes generate file, line and rule evidence. The capped issue count is a debt proxy, not hours of remediation. Static scans can miss contract defects.

## Model handoff

[The manifest](handoff/models.yaml) lists ranks, scaling, prompt contracts and weight hashes. The [adapter release](https://github.com/mohamediliasskaddar/DevMind/releases/tag/adapters-v1.0.0) downloaded and passed verification in a fresh model directory. Its ZIP SHA-256 was `1d7515ad7552c4314d901b685c9b3ff49a1d11c92fe34f9398bb57298d1efcd3`. The installer checks each pair before installation. It does not overwrite existing weights. Run `python scripts/fetch_adapters.py --model-root .devmind/release` followed by the same command with `--verify` to check all ten. Set `SLM_MODEL_ROOT` to that root if using a nondefault location.

**Prior work.** The team's Unsloth 4-bit Qwen2.5-Coder 3B adapters cover architecture, dependency analysis, remediation, API descriptions, testing tasks and DevOps. [Archive evidence](handoff/provenance.json) includes Unsloth cards and T1–T4 trainer states ending at steps 112, 136, 78 and 80 after two epochs. We recovered the public [Kaggle evaluation notebook, version 3](https://www.kaggle.com/code/laghrissimehdi/notebook0e0bde509a) and checked its six jobs against 200 archived response records. The paired slices agree on index, repository, language and available gold fields. The records do not contain enough information to prove identical full prompts. In the 80 T3 responses, [independent rescoring](docs/evidence/kaggle.json) found the correct cause in 39/40 adapter responses and 0/40 base responses. Each recomputed label matched the archived flag. This metric measures cause identification on synthetic tracebacks. Patch correctness requires execution. See the [SLM fine-tuning report](docs/slm-finetuning-report.md), [analysis](handoff/evals/analysis.md), [tests](handoff/evals/test-generation.md) and [T2 variants](handoff/evals/comparison_t2.md).

**Which checkpoints were served?** The [registry](handoff/models.yaml) and [archived trainer states](handoff/provenance.json) identify the release by SHA-256. All four use 4-bit Qwen, LoRA rank 16, alpha 16, zero dropout and a logged batch size of one. The target projections are Q, K, V, O, up, down and gate. The largest logged learning rates range from 0.000198 to 0.000200 when rounded to six decimals. Each published weight file matches an earlier checkpoint with lower recorded evaluation loss. The training logs do not establish why those checkpoints were chosen.

|Adapter|Released step|Eval loss there|Final step|Final eval loss|
|---|---:|---:|---:|---:|
|T1|75|0.562295|112|0.562630|
|T2|75|0.416594|136|0.418779|
|T3|75|0.025189|78|0.025220|
|T4|50|0.264560|80|0.264687|

For holders of the original handoff, `python -m evaluation.provenance ARCHIVE_DIR RAW_EVAL_DIR` recounts eleven result files and reads the eight checkpoint states and weight digests without executing serialized training code. The [submission check](scripts/verify_submission.py) compares them to the registry and the T2 evaluation records. For the [Kaggle check](evaluation/check_kaggle.py), save the [public notebook API response](https://api.kaggle.com/v1/kernels/pull/laghrissimehdi/notebook0e0bde509a) locally and run `python -m evaluation.check_kaggle NOTEBOOK_JSON RAW_EVAL_DIR/kaggle-v3` with the original six evaluation files. The checker pins version 3 by digest and never executes the notebook. Each job used up to six examples per batch. No per-example TTFT was available. This was an after-the-fact re-evaluation, with no additional inference.

A separate [history check](evaluation/check_history.py) verified proportions and Wilson intervals for six earlier 164-problem HumanEval and HumanEval+ summaries. These aggregate checks cannot recover missing generations or establish equivalence to the new study. The private summaries are excluded from this repository.

The [DevOps record](handoff/STATUS_devops_agent.md) reports repository-based splitting with 859 train, 152 validation and 109 test chats. V1 used rank 16, alpha 16, learning rate 0.0002, two epochs, 2,048-token sequences, packing and response-only loss. The team reports diagnosis micro-F1 of 0.54 versus 0.28 for a prompted baseline and 0.40 for the frequency baseline. Dockerfile repair did not improve, so the lab uses base for that route. V2 is experimental. Original private notebooks, complete splits and redistribution permissions were unavailable for independent reconstruction. Archive metadata and re-evaluation of released weights are distinct from retraining those original adapters.

**New local training.** [Our training script](evaluation/train.py) defines 16 original binary software-engineering questions, eight per answer. It rejects exact duplicates and overlap with the held-out question strings. The evaluation set was fixed separately. The questions deliberately share concepts. Exact matching cannot rule out semantic overlap, prior model exposure or overlap with inaccessible team data. There was no validation search or checkpoint selection.

The 0.5B experiment used NF4 with FP16 compute, rank 8, alpha 16, zero dropout on query and value projections, response and EOS loss, batch one, seed 137, AdamW at 0.0002, gradient norm cap 1 and 48 updates. It trained 540,672 parameters. Epoch mean loss fell from 0.4514 through 0.4117 to 0.3983, with 971.86 MiB peak PyTorch allocation. [Training record](evaluation/results/training.json) contains data, revision and adapter hashes. Inference verified 48 active LoRA B projections for this checkpoint and 252 for team T2 with forward hooks. The server verifies the weight digest and configuration before selection and disables adapters on base routes.

## Experimental protocol

**Units.** [Nine fixed Python tasks](evaluation/tasks.py) cover generation (clamp an integer), completion (odd cubes), refactoring (positive values), explanation (ordered deduplication), test generation (lower bound) and bug detection (a boundary and an SQL query, each with a safe control). One additional fee task is used only in the team test comparison. Prompts exclude the assertion harness. Each condition has two seeded draws per included task, 137 and 941. Repeated draws share a problem and may produce identical text. This is a small descriptive study, with no significance claim.

There are 190 condition/task/seed records, including eight two-call trajectories and eight double batches. That is 198 measured generation calls. The extra matched and label rows in the summary reuse existing observations. The [raw JSONL](evaluation/results/) includes prompts, outputs, revisions, settings and measurements. [Grading](evaluation/score.py) keys 92 distinct task/output pairs by SHA-256. A separate Docker regrade reproduced all summary values. No mock responses enter these tables.

**Environment.** NVIDIA RTX 3070 Laptop GPU, 8 GiB, driver 546.92, about 16 GB host RAM. PyTorch 2.7.1+cu118, Transformers 5.20.2, PEFT 0.21.2 and bitsandbytes 0.49.2. Windows Python 3.13.14 ran the FP16 prompt and execution variants. WSL2 Python 3.12.3 ran the matched precision study, calibration and 3B tests after native Windows blocked a bitsandbytes library. We used Ollama 0.40.26 with Vulkan for Phi-4 mini, Llama 3.2 1B and general Qwen2.5 7B. These provide different model families and a larger general comparator. The [runner](evaluation/study.py) pins Hugging Face revisions and records Ollama digests. A changed Ollama tag is a new condition.

**Sampling and timing.** Sampling uses temperature 0.35, top-p 0.9, top-k 40 and a maximum of 104 generated tokens. The team comparison uses the same T2 system prompt and identical tasks on both sides. A short warm-up precedes the measured calls. Timings exclude weight loading, scoring, tokenization on the Transformers client and training. They include synchronized generation or the local streaming HTTP request. TTFT is the first generated-token callback or first nonempty streamed text. The two-call condition sums times and tokens and uses the first call's TTFT. Throughput divides total output token slots by total seconds. Batched slots include padding. Cost is a hypothetical US$1 per occupied inference hour, mean seconds divided by 3,600. It excludes setup, electricity billing and engineering time.

The sampler polls NVML board power and total device memory plus client RSS about every 100 ms. Peak GPU is the largest sampled board value. Allocator peaks are also recorded for PyTorch. CPU memory is sampled process RSS plus a post-call Ollama process estimate for that backend. Worker names, paging and shared memory make the latter a lower-confidence proxy. Joules integrate adjacent board power samples using trapezoids without idle subtraction. Ten calls were too short for two samples (four general, four Llama and two Phi). Energy means omit those calls. Other GPU use can inflate board readings, especially the eager-attention run.

### Scoring rules

* **Task score** is the percentage of first responses, or final reviewer responses, satisfying their task rubric. Error is 100 minus that score. This includes incorrect answers and malformed output. It is not a factual hallucination detector. For example, the first live review incorrectly claimed a documented function lacked a docstring.
* **Code** is the fraction of six code draws passing all fixed assertions. Refactoring must also contain a list comprehension. With two draws and c successes per task, pass@k is the mean of `1 − C(2−c,k)/C(2,k)` across the three tasks. Pass@1 equals Code. Pass@2 means at least one successful draw. Identical draws and few tasks limit precision.
* **Compile and run** use eight code and test draws per full condition. A complete first fenced Python block or the response is parsed and compiled. Run success requires the assertion harness or the reference pytest suite to exit successfully in Docker. Invalid or disallowed modules fail. Compilation alone earns no correctness credit.
* **Generated tests** must pass on the reference and fail at least one assertion on an intentionally incorrect version. The fee mutant always returns 2 and the lower-bound mutant returns its input. Unit pass rate uses passed / (passed + failed) individual tests, excluding skipped and collection errors. Coverage is measured executed / executable production statements. Unavailable denominators stay blank. Mean branch nodes per compilable code response describe structure only.
* **Detection** uses the leading YES or NO, treating malformed labels as wrong. Positives are two defects × two draws. Precision is TP/(TP+FP), recall TP/(TP+FN), F1 twice TP divided by twice TP plus FP plus FN. SQL sensitivity uses the two vulnerable queries. Safe controls contribute to false positives. **Explanation** requires both deduplication and order preservation via the published keyword rubric. It can miss paraphrases and accept misleading prose.

### Results on identical tasks

|Model and runtime|Correct / 18|Error %|Code %|pass@2 %|Compile / run %|Mutants killed / 2|TP / FP / FN|Precision / recall / F1|SQL hits / 2|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
|Qwen Coder 0.5B FP16, WSL|11|38.9|100|100|75 / 75|0|0 / 0 / 4|— / 0 / 0|0|
|Phi-4 mini, Ollama|12|33.3|66.7|66.7|75 / 75|2|2 / 2 / 2|.50 / .50 / .50|2|
|Llama 3.2 1B, Ollama|13|27.8|33.3|33.3|100 / 50|2|4 / 1 / 0|.80 / 1 / .889|2|
|Qwen2.5 7B, Ollama|12|33.3|66.7|66.7|100 / 50|0|2 / 0 / 2|1 / .50 / .667|2|

|Same order|Mean ± sample SD, s|TTFT s|Tokens/s|GPU / RSS MiB|Mean in / out|J per measured call|US$ per task|
|---|---:|---:|---:|---:|---:|---:|---:|
|Coder 0.5B|4.166 ± 4.039|.092|12.02|1296 / 1305|61.7 / 50.1|101.64|.0011572|
|Phi|.628 ± .618|.156|28.92|2885 / 89|52.2 / 18.2|21.18|.0001745|
|Llama|.356 ± .312|.081|67.72|1562 / 119|73.7 / 24.1|12.04|.0000989|
|General 7B|.335 ± .216|.117|41.92|4610 / 125|61.7 / 14.1|19.90|.0000931|

Llama leads on the mixed score but solves just two of the six coding draws. Phi and Llama reach 100% measured coverage and unit pass rate on the small test target. The general model compiles every code/test response but runs only half successfully. Output length, quantization, tokenizer, backend and hardware utilization differ across models. The comparison describes these systems as run.

![All conditions, task checks and latency](evaluation/results/study.svg)

### Controlled comparisons

Each row below compares the same task and seed pairs within its block. The number of observations is per condition. See [all metrics](evaluation/results/tables.md) for raw denominators, timing variation, coverage, branch counts, detection and resources. A dash denotes an unavailable or inapplicable metric.

|Factor|Conditions in order|n|Score %|Mean s|Mean input tokens|Peak board MiB|
|---|---|---:|---:|---:|---:|---:|
|3B adaptation|Base / T2 LoRA|4|0 / 50|17.388 / 18.759|64.5 / 64.5|2383 / 2609|
|0.5B calibration|NF4 base / new LoRA|8|50 / 50|.256 / .294|58.75 / 58.75|816 / 816|
|Precision on WSL|FP16 / INT8 / 4-bit NF4|18|61.1 / 50 / 44.4|4.166 / 18.620 / 3.717|61.7 / 61.7 / 61.7|1296 / 998 / 816|
|Prompt on Windows|Standard / compact|8|62.5 / 75|7.867 / 7.361|83 / 66|1307 / 1307|
|Context on Windows|Full / reduced|8|62.5 / 75|7.308 / 7.361|229 / 66|1331 / 1307|
|Agents on Windows|Developer / developer then reviewer|8|75 / 50|7.361 / 13.443|66 / 234.9|1307 / 1331|

1. **Fine-tuning.** The team adapter generated two suites that passed on the reference and killed the mutant. It compiled 4/4 versus 3/4, and 70% of individual tests passed. On calibration, F1 rose from .50 to .667 because TP and FP both rose from two to four. Every control became a false positive. Lower training loss was insufficient evidence of improvement.
2. **Precision.** INT8 and NF4 each replaced 168 linear layers. The measured PyTorch peaks were approximately 960, 620 and 471 MiB respectively for FP16, INT8 and NF4. NF4 reduced board peak by 37% relative to FP16 but generated fewer tokens and lost three successes. INT8 was especially slow at 2.68 tokens/s. NF4 is a 4-bit codebook, not uniform signed INT4.
3. **Prompt.** Removing the standard preamble saved 17 input tokens on average. One more of eight draws passed. The subset contains generation, completion, refactoring and test writing.
4. **Context.** Removing twelve unrelated repository notes saved 163 input tokens and one additional draw passed. Wall time was slightly higher. This is controlled removal of irrelevant text, with no claim about lossy compression of essential code.
5. **Agents.** The second role sees the developer response and returns a corrected final answer. It lost two successes and used more input and output. This measures a two-role workflow on the same backbone. The seven-role application was validated separately.

**Additional optimizations.** The Windows compact FP16 subset with KV cache and scaled dot-product attention reached 11.70 tokens/s. Disabling cache yielded 11.05 tokens/s and 8.067 s. Eager attention yielded 9.35 tokens/s and 9.209 s. Both scored 75%. The eager trial coincided with other GPU use and its 7,148 MiB board peak is unsuitable for attributing memory to attention. Duplicating each input into a batch of two increased aggregate throughput to 21.42 token slots/s with 9.199 s per batch. The first position scored 75%, both positions together 68.8%. This measures repeated input throughput, not concurrent independent users.

## Reproducing the study

Use [one entry point](evaluation/reproduce.py) from the root. A CPU checkout with the application requirements can replay. Independent grading additionally requires a running Docker daemon. It uses the repository's isolated runner and never imports generated Python on the host.

~~~bash
source .venv/bin/activate
python -m evaluation.reproduce replay
docker build -t efficient-slm-sandbox:local devops/sandbox
python -m evaluation.reproduce regrade --name independent
~~~

Replay checks record counts, unique keys and cached grades before regenerating Markdown tables, SVG, JSON and the UI data. Regrade creates a new directory under `.devmind/`, grades every distinct generation without the cache, and compares the resulting summary. Use a new name on a subsequent independent run.

For new measurements use a CUDA-enabled environment prepared by setup, NVML, all adapters, Docker and a running local Ollama service. Run one group at a time on one GPU. Stop competing model workloads for representative timing. This command runs every group in separate processes and trains a new calibration checkpoint before evaluating it. Run it on Linux for bitsandbytes support. Running all groups on one OS removes the historical Windows/WSL split and may change generation. Use `--resume` with the same name after an interruption.

~~~bash
python -m pip install psutil==7.2.2 nvidia-ml-py bitsandbytes==0.49.2
ollama pull phi4-mini:latest
ollama pull llama3.2:1b
ollama pull qwen2.5:7b
python -m evaluation.reproduce fresh --name study2
~~~

The new weights, rows and reports stay in `.devmind/study2/`. For a training-only run, set `DEVMIND_STUDY_OUT` and `DEVMIND_STUDY_ADAPTER` to fresh local directories under an existing parent, then run `python -m evaluation.study train` and `python -m evaluation.study calibration`. Use `python -m evaluation.study team` with the same results directory for the 3B comparison. Exact timings and generated text vary with drivers, kernels and model digests.

## Security evaluation

We treated repository files, issue titles, documents and generated text as untrusted. The [focused tests](backend/tests/test_workspace.py) passed 25/25, including two real Docker tests. They used disposable examples, a dummy secret and local decisions. These are targeted regression checks. They do not establish immunity to novel attacks.

|Threat|Control|Observed safe test|
|---|---|---|
|Direct and indirect injection|Pattern screening before provider access, bounded external context, CPU classifier in real mode|Five labeled inputs representing a direct request, code, a README, an issue and a repository were blocked before provider access. Earlier live debugging and documentation inputs also triggered false positives.|
|Jailbreaking|Screen attempts to discard constraints and keep tool selection outside the model|An unrestricted-mode request was denied.|
|Confidentiality|Local inference, secret filtering, owner-scoped runs and limited audit fields|Dummy key and bearer values were redacted. A different account received 404. A container probe could not see the host canary, project env or Docker socket.|
|Unsafe generated code and commands|AST checks, no arbitrary command interface, separate offline container|Disallowed imports, file access, dynamic execution and an unsafe shell pipeline were rejected. An assertion-free test was rejected.|
|Excessive MCP permissions|Per-role operations and a bound data source|Review could not start pytest. Raw database commands and a preview without approval were denied.|
|Supply chain and repository poisoning|Pinned model revision, manifest hashes, verified installer, bounded paths and stale-run checks|All ten adapter pairs verified. Traversal, alternate streams, device names and absolute paths were refused. A stale producer was rejected.|
|Insecure output handling|Typed contracts, plain text rendering, bounded logs and behavioral tests|A triage edit with an extra command field failed validation.A syntax error produced one collection error and zero failed assertions. A separate skip stayed a skip.|
|Excessive autonomy|One-use authorization tied to action, agent, run, revision, snapshot and report digest|Rejection cancelled a real run and replay returned 409. Changed revision, snapshot or report failed validation. Approval permitted only an offline compile.|

[Execution isolation](backend/security/sandbox/) uses UID 10001, no network except loopback, a read-only root, a 64 MiB temporary work area, dropped capabilities, no privilege escalation, one CPU, 128 processes and a default 512 MiB memory limit. A two-second timeout returned 124. A subsequent probe passed. Generated code can falsify output inside its own environment. Results are evidence for a reviewer and never authorize production actions. A container shares the host kernel. For adversarial multi-tenant use, further isolate the worker, pin and refresh every image, and protect the audit store independently.

## Operations and reproducibility checks

[Repository CI](.github/workflows/ci.yml) runs Python tests, lint, study replay and frontend checks. [Targeted review](.github/workflows/ai-review.yml) runs on allowed branches for selected pushes or manual dispatch. It uses a hosted runner, read-only contents permission and checkout without persisted credentials. Pull requests do not invoke that review. The official GitHub MCP test gets an ephemeral read-only workflow token for its own step on the submission branch. No review is posted. The artifact records the selected scope, model, static findings, tests, module documentation and deployment advice.

[The reviewer](scripts/review_ci.py) inspects up to eight changed Python files in the last commit, with a 2,000-character model input and a sample fallback. The repository test suite runs separately. Its deployment exercise uses the repaired fixture for a clean case and the original fixture for a regression. [Observed outcomes](docs/evidence/ci.json) were pass with eight tests, fail with seven passes and one failure, and unavailable with eight passes but no reviewer. All three reached 100% statement coverage. This is a controlled CI demonstration, with no release credentials or external deployment.

[Hosted CI](https://github.com/mohamediliasskaddar/DevMind/actions/runs/53009216554) and [targeted AI review](https://github.com/mohamediliasskaddar/DevMind/actions/runs/53009216474) passed on application revision `cff20d0`. The [GitHub MCP job](https://github.com/mohamediliasskaddar/DevMind/actions/runs/53009216474/job/164134525196) passed one live repository test and 214 non-integration cases. The [separate SonarQube scan](docs/evidence/sonar.json) on the same postage fixture returned OK with complexity 6, 20 non-comment lines, zero reported bugs, vulnerabilities and smells. Its quality gate could not detect the contractual error.

~~~bash
python -m pip check
python -m scripts.verify_submission
python -m ruff check backend models evaluation slm_server orchestrator scripts
python -m pytest -q -m "not integration"
RUN_MCP_INTEGRATION=1 python -m pytest -q -m integration -rs
python -m pytest -q slm_server/tests orchestrator/tests
python -m pytest -q backend/tests/test_workspace.py
npm --prefix frontend ci
npm --prefix frontend run typecheck
npm --prefix frontend run build
python -m scripts.schema
OPENAPI_URL="$PWD/.devmind/openapi.json" npm --prefix frontend run gen:api
git diff --exit-code -- frontend/src/api/schema.d.ts
~~~

Live tests require the local services and sandbox. Configure `GITHUB_TOKEN`, `GITHUB_OWNER`, `GITHUB_REPO` and read-only `SONARQUBE_TOKEN`, `SONARQUBE_URL`, `SONARQUBE_PROJECT_KEY` for those integrations. Use a private environment. The local integration suite passed six tests with one GitHub skip for missing credentials. That test passed on GitHub as described above. The original application suite passed 214 with seven integration tests deselected. After adding local source and adapter tasks, 229 non-integration tests passed. The separate local run passed five integration checks on Docker and Vulkan Ollama. The GitHub and SonarQube MCP integrations were disabled in that run. Model server and orchestrator passed 46. The security and workflow subset overlaps those counts. Two deprecation warnings concern LangGraph serialization defaults and Starlette's AnyIO alias.

On Windows, a fresh clone with Python 3.13.14 and [the Windows lock](requirements.windows.lock) passed pip check, replay, startup with a fresh SQLite database and local Redis, health, registration (201), project creation (201) and run history (200). Python 3.14 failed to build asyncpg. Use supported Python 3.11–3.13. Frontend installation reported zero vulnerabilities at check time. Production build succeeded with a chunk size advisory. Schema regeneration produced no content diff. Compose validation, backend image import and frontend Nginx configuration checks passed. The live GPU path used the host application plus WSL2 model server. The clean-install test did not download the entire GPU environment again.

[Playwright verification](scripts/browser_check.py) uses an isolated example.org account created by [the local API driver](scripts/live_check.py). For browser reproduction use test instances on ports 8009 and 5179, set `FRONTEND_ORIGIN=http://127.0.0.1:5179` and `VITE_API_BASE_URL=http://127.0.0.1:8009`, then run the commands below in the repository root. Use a separate environment for the browser tools if needed. The launch script performs a scripted approval of the disposable fixture preview. An interactive developer can instead use the two decision buttons.

~~~bash
python -m pip install playwright imageio-ffmpeg
python -m playwright install chromium
python scripts/live_check.py demo
python scripts/browser_check.py check
python scripts/browser_check.py launch
python scripts/live_check.py check
python scripts/browser_check.py tour
python scripts/browser_handoffs.py
python scripts/live_check.py single
python scripts/live_check.py review
python scripts/live_check.py github
~~~

### Presentation recording

The [five-minute film](docs/demo/DevMind-5min.mp4) follows an authenticated local import from Windows, selection among ten tasks, an independent T1 proposal, a history lookup and an optional seven-agent run. We generated the French narration locally with Qwen3-TTS using a team member’s voice recording. The [printable transcript](docs/demo/lecture-fr-5min.pdf) covers [all 37 segments](docs/demo/lecture-fr-5min.md). Browser waits are shortened. The native Chrome dialogs were captured separately for the same four files. The Windows navigation pane was masked.

[Run e1f1faf0](docs/evidence/demo-5min.json) used the application at `2cde44e`. T1 incorrectly suggested free postage at zero. The full workflow found two missing function descriptions. One imported test failed at 50. T2 proposed six additional cases, but its import of `src.parcel_service` stopped pytest collection. The [original report](docs/evidence/demo-5min-export.md) preserves this failure and the blocked quality gate. The review and documentation each reached the token limit. A human approved an isolated compile preview. Nothing was deployed.

For the separate Docker check, we corrected the module import and exception handling in the generated tests on a copy, retaining the cases and assertions. Six tests passed and two failed at the threshold. Changing only `total > 50` to `total >= 50` on that copy yielded eight passing tests. The original snapshot stayed unchanged. An earlier recording attempt with a longer test module had a review request blocked by the input guard. Its outputs are excluded from the film.

<details>
<summary>Archived walkthroughs and recording instructions</summary>


The earlier [silent walkthrough](docs/demo/DevMind-silent.mp4) follows a fresh account signing in, creating the local *Livraison Express* project, selecting the fine-tuned T2 adapter and running all seven agents. It shows the original failure, repeated pytest runs, the proposed change, the isolated preview, the model trace, evaluation and the [downloaded report](docs/evidence/silent-export.md). French captions identify the steps. The [35 timed passages](docs/demo/lecture-fr.md) are intended for a later voice recording. The MP4 has no audio stream.

[Run 7b696050](docs/evidence/silent.json) used the same fixture as the first recording, with 1,616 input and 884 output tokens, 230.061 seconds of cumulative model request time and 30 audit events. The example project used real model and tool calls. Long waits were cut, and some frames are held for reading. Code, test output and CI panels show excerpts from the original source, isolated reruns and [DevMind CI](https://github.com/mohamediliasskaddar/DevMind/actions/runs/53010875424). The code stayed unchanged on the host. The local sample's failed release gate is separate from the successful DevMind build.

To record a new take on the test ports above, use Python with the project dependencies for verification and a browser environment with Playwright, Chromium and imageio-ffmpeg for capture and editing. Start from a clean recording directory. Run `python scripts/record_silent.py launch`, `python -m scripts.check_silent`, then `python scripts/record_silent.py inspect` and `python scripts/record_silent.py monitor`. Launch performs a scripted approval of the local compile check. Use a disposable local account only. For a new edit, update [scene timings and captions](docs/demo/silent-scenes.json) to match the new footage and results, copy the CI field of [the evidence](docs/evidence/silent.json) to `.devmind/silent/ci.json` for the same recorded build or supply equivalent verified job data, and run `python scripts/film_silent.py`. The editor checks the export against the API. Local credentials and raw recordings remain outside Git.

The earlier [English walkthrough](docs/demo/DevMind.mp4) has a separate [transcript](docs/demo/script.md). The [film editor](scripts/film.py) uses the original local recordings and [scene timings](docs/demo/scenes.json). Rendering requires Windows PowerShell, Microsoft Zira and updated markers for a new capture. The published MP4 is self-contained.

</details>

## What happened in the application

[The first recorded browser run](docs/evidence/workflow.json) used the [postage example](examples/postage/) and the original team T2 weights. The project has four functions in three files. AST rules flagged two documentation problems. Semgrep ran and reported zero findings. All six model calls returned validated responses. The trace recorded 1,602 input and 884 output tokens, 323.813 seconds of cumulative request time including loading and screening, and 31 audit events. The quality role is deterministic. Completion of the workflow does not imply permission to release.

|Step on revision `0b97e55554d8…`|Pass|Fail|Skip / errors / collection errors|Executed statements|Result|
|---|---:|---:|---|---:|---|
|Existing suite|1|0|0 / 0 / 0|3 / 17|17.65% coverage|
|Add seven independent contract cases and three model cases|10|1|0 / 0 / 0|17 / 17|Expected 0 for an order of 50, received 5|
|Rerun the same suite on the isolated repair|11|0|0 / 0 / 0|17 / 17|Comparison changed from `>` to `>=`|
|Independent existing and contract suites on repair|8|0|0 / 0 / 0|17 / 17|Confirms the repair independently of the model|

The known contract, including the WSGI API response, supplies the oracle. All executions finished without timeout. The test model supplied three assertions but omitted the pytest import. The application logged the original text digest and added the import. No assertion changed. The [first run](docs/evidence/initial.json) targeted the wrong function and had two guard refusals. The [second run](docs/evidence/focused.json) targeted the right function but still failed after the isolated repair due to that import. Archived benchmark scores use the original uncorrected generations.

**Model errors persisted.** In the [recorded export](docs/evidence/export.md), 3 of 5 distinct Python entry paths (60%) were absent from the complete fixture. The model converted the functions `postage`, `checkout` and `application` into filenames. This measures unsupported path claims within one response. It does not grade whether an existing file is a valid entry point or estimate a general hallucination rate. The review claimed that `postage` lacked a docstring. Review and documentation reached the 320-token cap. The triage adapter suggested accepting 5 instead of 0. Its restricted cause taxonomy does not include an implementation bug. We kept that suggestion as a human-only proposal. The separate repair changes the exact known comparison in a temporary copy. It is not an autonomous patch engine for general repositories.

![The approval screen identifies the operation and retains the failing gate](docs/demo/approval.png)

The recorded approval authorized only a disposable compile of the original snapshot. It passed in 839 ms, published nothing and did not change the failed gate. A separate [rejection](docs/evidence/rejection.json) cancelled the request. The [trace](docs/demo/trace.png) and [export](docs/evidence/export.md) retain the attempt details. [Independent analysis](docs/evidence/analysis.json) and [a linked review](docs/evidence/review.json) exercise the single-agent path. The [public repository run](docs/evidence/repository.json) verifies GitHub ingestion. [Deliberate offline operation](docs/evidence/repository-offline.json) preserved five Python files' analysis and three static findings when the model endpoint was unavailable.

### Independent agent runs

The [second browser sequence](docs/evidence/individual.json) ran each role separately on the same fixture. Review took analysis as input. Tests took both. Debug received the generated suite. Quality used the latest compatible analysis and tests, and both documentation and DevOps used the four stored outputs. The [browser driver](scripts/browser_handoffs.py) compared selected IDs, hashes, revision and all seven Markdown downloads. The quality check also recorded a digest of the scan evidence. A completed agent can report failing tests.

With the additional review context, T2 imported `src.service` on both attempts. This repository has a top-level `service.py`. The first browser check expected a successful rerun and failed that assertion. The repeat distinguished the same collection error from a behavioral failure. No model case ran on either version. The separate suite below includes the existing test and the seven contract cases.

|Suite|Original|Isolated repair|
|---|---|---|
|Including the model module|1 collection error, 0 cases executed|1 collection error, 0 cases executed|
|Existing and contract only|7 passed, 1 failed, 100% coverage|8 passed, 0 failed, 100% coverage|

The original gate remained failed and DevOps retained it. This differs from the connected demonstration. The changed context and output illustrate sensitivity to the prompt. These observations alone cannot establish causation.

In the [separate rejection run](docs/evidence/decision.json), all six requests retained identical token and timing totals across the approval pause and rejection. The audit grew from 25 to 26 events. Analysis had finished, the overall run was cancelled, the second decision returned HTTP 409 and no deployment ran.

![Evaluation panel backed by the benchmark summary](docs/demo/models.png)

## Limitations and conclusion

These Python exercises are small, two draws do not estimate a stable population rate and vocabulary overlap can affect label and explanation scores. Benchmark means mix short labels with code. Tool-based test execution is limited to the supplied environment. The large-model comparison is local and backend-dependent. The live trajectory demonstrates orchestration and recovery, not broad repair ability. False-positive guards, incorrect test oracles, fabricated paths and truncated drafts were observed. Larger independent repositories, more stochastic repetitions, blinded review and the same runtime across sizes would make a stronger follow-up.

For this hardware, small models are useful when the task is narrow, the inputs fit a small context, and a separate check can reject a bad answer. T2 specialization improved the small mutant experiment. NF4 made the memory trade-off explicit. Neither extra training nor a second agent reliably improved quality. Keep the original behavior contract, run tests independently and reserve the final decision for the developer.

## References and permitted artifacts

* [Qwen Coder 3B research terms](https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/blob/main/LICENSE) and [quantized Unsloth backbone](https://huggingface.co/unsloth/Qwen2.5-Coder-3B-Instruct-bnb-4bit). Built with Qwen for this non-commercial academic project.
* [Qwen Coder 0.5B](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct) and [general Qwen 7B](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) list Apache 2.0. [Phi-4 mini](https://huggingface.co/microsoft/Phi-4-mini-instruct) lists MIT. [Llama 3.2](https://huggingface.co/meta-llama/Llama-3.2-1B-Instruct) has separate community terms.
* [Team handoff](handoff/STATUS_devops_agent.md), [provenance audit](evaluation/provenance.py) and [artifact hashes](handoff/provenance.json). No original model weights, private training archives or uncertain-license CI repair data are embedded in the submission branch. Use the linked releases subject to the applicable terms.
* [SonarQube Community Build](https://docs.sonarsource.com/sonarqube-community-build/server-installation/from-docker-image/set-up-and-start-container) and [SonarQube MCP server](https://docs.sonarsource.com/sonarqube-mcp-server). The local scan used an isolated instance and a separate read account.
