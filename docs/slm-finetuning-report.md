# DevMind SLM Architecture & Fine-Tuning Technical Report

## Table of Contents

1. [Executive Overview & Architectural Vision](#1-executive-overview--architectural-vision)
   - [Agent & Adapter Portfolio](#agent--adapter-portfolio)
2. [System Architecture & Engineering Design](#2-system-architecture--engineering-design)
   - [End-to-End Adapter Factory Pipeline](#21-end-to-end-adapter-factory-pipeline)
   - [Multi-Agent Runtime Orchestration](#22-multi-agent-runtime-orchestration)
3. [Unified Fine-Tuning Methodology](#3-unified-fine-tuning-methodology)
4. [Code Analysis Agent (`stage1` – `stage4`)](#4-code-analysis-agent-stage1--stage4)
   - [Stage 1 — Architecture & Business Domain Profiling (`stage1`)](#41-stage-1--architecture--business-domain-profiling-stage1)
   - [Stage 2 — Dependency & Dead-Code Triage (`stage2`)](#42-stage-2--dependency--dead-code-triage-stage2)
   - [Stage 3 — Security Vulnerability Verification & Patching (`stage3`)](#43-stage-3--security-vulnerability-verification--patching-stage3)
   - [Stage 4 — OpenAPI Endpoint Contract Extraction (`stage4`)](#44-stage-4--openapi-endpoint-contract-extraction-stage4)
   - [Cross-Stage Code Analysis Summary](#45-cross-stage-code-analysis-summary)
5. [Test Generation Agent (`t1` – `t4`)](#5-test-generation-agent-t1--t4)
   - [Single-Source Multi-Task Dataset Architecture](#51-single-source-multi-task-dataset-architecture)
   - [Unified Training Pipeline & Convergence](#52-unified-training-pipeline--convergence)
   - [Benchmark Results & Hybrid Routing Design](#53-benchmark-results--hybrid-routing-design)
6. [Serving, Orchestration & Reproducibility](#6-serving-orchestration--reproducibility)

---

## 1. Executive Overview & Architectural Vision

DevMind is a multi-agent software engineering platform powered by a **Small Language Model (SLM)** architecture built on a single shared 3B-parameter backbone, **`Qwen/Qwen2.5-Coder-3B-Instruct`**. Rather than relying on expensive, high-latency frontier APIs or monolithic general-purpose LLMs, DevMind adopts a **Shared-Backbone Multi-LoRA Architecture**: one 4-bit quantized base model stays resident in memory while lightweight, task-specialized LoRA adapters (~115 MB each, training only **0.96%** of model weights) are dynamically activated per pipeline stage.

This design was engineered around four core principles:

* **Deterministic Static Analysis + Targeted Neural Reasoning:** Static analyzers (AST parsers, dependency analyzers, security scanners, and sandboxed test runners) handle exhaustive repository traversal and distill compact, high-signal context packs. The SLM focuses exclusively on semantic reasoning, triage, contract extraction, and code synthesis rather than parsing noisy raw codebases.
* **Multi-LoRA Specialization over Monolithic Fine-Tuning:** Empirically testing a vulnerability-tuned adapter (`stage3`) on architecture, dependency, and OpenAPI tasks revealed cross-task interference (such as injecting unified diff `@@` hunks into unrelated JSON fields). Isolating each capability into its own dedicated LoRA adapter eliminates task interference while keeping serving memory flat—only a single 3B base model is ever loaded in VRAM.
* **Contract-First Agent Orchestration:** Every agent node in the LangGraph workflow communicates through strict, versioned prompt tags (`[STAGE 1]`–`[STAGE 4]`, `[STAGE T1]`–`[STAGE T4]`), deterministic decoding (`temperature=0` / `do_sample=False`), and Pydantic-validated JSON or raw-code output contracts.
* **Data-Driven Hybrid Routing:** Because all adapters share a single base model, the orchestrator selectively activates LoRA weights where specialization yields decisive structural and domain accuracy gains, while seamlessly routing broad generative tasks directly to the base model via adapter toggling (`disable_adapter()`) at zero extra memory cost.

### Agent & Adapter Portfolio

| Agent | Stage / Module | Specialized Responsibility | Execution Strategy | Output Contract |
| :--- | :--- | :--- | :--- | :--- |
| **Code Analysis** | `stage1` | Architecture & business-domain profiling | Fine-tuned LoRA ($r=16, \alpha=16$) | Strict 7-key JSON |
| **Code Analysis** | `stage2` | Unused dependency & dead-code triage | Fine-tuned LoRA ($r=16, \alpha=16$) | Strict 3-key JSON |
| **Code Analysis** | `stage3` | Security vulnerability verification & patching | Fine-tuned LoRA ($r=16, \alpha=32$) | Strict 7-key JSON + unified diff |
| **Code Analysis** | `stage4` | HTTP endpoint & OpenAPI contract extraction | Fine-tuned LoRA ($r=16, \alpha=16$) | Strict 6-key JSON |
| **Test Generation** | `t1` | Structured test scenario planning | Fine-tuned LoRA ($r=16, \alpha=16$) | Strict JSON scenario list |
| **Test Generation** | `t2` | Full unit-test file synthesis | Base 3B backbone + syntax guardrails | Raw Python / Java test code |
| **Test Generation** | `t3` | Automated test-failure root-cause triage | Fine-tuned LoRA ($r=16, \alpha=16$) | Strict JSON diagnosis + fix |
| **Test Generation** | `t4` | Targeted coverage-gap test synthesis | Fine-tuned LoRA ($r=16, \alpha=16$) | Raw additional test method |

---

## 2. System Architecture & Engineering Design

### 2.1 End-to-End Adapter Factory Pipeline

Each specialist adapter follows a standardized, reproducible data-to-deployment factory built for compute-efficient execution on a single Kaggle NVIDIA Tesla T4 GPU (14.56 GB VRAM).

```mermaid
flowchart LR
    A[Public Code Corpora<br/>GitHub Repos & CVEfixes] --> B[Static Parsing & Filtering<br/>AST, Repo-Level Splits]
    B --> C[Automated Label Synthesis<br/>Teacher Distillation, Fix Diffs, Rules]
    C --> D[ChatML JSONL<br/>Tagged Prompts & Contracts]
    D --> E[4-bit QLoRA Training<br/>Unsloth + Completion-Only Loss]
    E --> F[Lightweight LoRA Adapter<br/>~115 MB / 0.96% Params]
    F --> G[Head-to-Head Evaluation<br/>Base vs. Fine-Tuned]
```

### 2.2 Multi-Agent Runtime Orchestration

At inference time, a single LangGraph workflow orchestrates deterministic pre-processors, a shared `Qwen2.5-Coder-3B-Instruct` engine with hot-swappable LoRA adapters, and post-processing validators.

```mermaid
flowchart TD
    R[Target Repository] --> PRE[Static Analysis Layer<br/>AST Skeleton, Deps, SAST, Routes]
    PRE --> ROUTER{Shared 3B Backbone<br/>Dynamic LoRA Router}

    subgraph CA [Code Analysis Agent]
        S1[stage1 LoRA<br/>Architecture Profile]
        S2[stage2 LoRA<br/>Deps & Dead Code]
        S3[stage3 LoRA<br/>Vuln Triage & Patch]
        S4[stage4 LoRA<br/>OpenAPI Contract]
        S1 --> S2 --> S3 --> S4
    end

    subgraph TG [Test Generation Agent]
        T1[t1 LoRA<br/>Test Plan]
        T2[Base 3B Backbone<br/>Full Test Synthesis]
        SB[Sandboxed Runner<br/>pytest / JUnit 5]
        T3[t3 LoRA<br/>Failure Triage]
        T4[t4 LoRA<br/>Coverage Gap Test]
        T1 --> T2 --> SB
        SB -->|Failure| T3
        SB -->|Coverage Gap| T4
    end

    ROUTER --> S1
    ROUTER --> T1
    S4 --> VAL[Pydantic & Syntax Validators<br/>Structured DevMind Output]
    T3 --> VAL
    T4 --> VAL
```

---

## 3. Unified Fine-Tuning Methodology

To maximize generalization, prevent data leakage, and guarantee strict formatting compliance across all adapters, both the Code Analysis and Test Generation pipelines share a disciplined QLoRA training stack.

| Configuration Component | Specification & Engineering Rationale |
| :--- | :--- |
| **Base Backbone** | `Qwen/Qwen2.5-Coder-3B-Instruct` (3,115,872,256 total parameters), loaded in 4-bit quantization via Unsloth |
| **Parameter Efficiency** | LoRA rank $r = 16$, dropout $= 0$, targeting all 7 linear projections (`q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`) — exactly **29,933,568 trainable parameters (0.96%)** |
| **LoRA Scaling ($\alpha$)** | $\alpha = 32$ for diff-heavy vulnerability patching (`stage3`); $\alpha = 16$ for structured JSON and test stages (`stage1`, `stage2`, `stage4`, `t1`–`t4`) |
| **Completion-Only Loss** | `train_on_responses_only` applied across **both** Code Analysis and Test Generation pipelines, masking `<\|im_start\|>user\n` prompts so gradients update exclusively on target `<\|im_start\|>assistant\n` outputs |
| **Prompt-Masking Verification** | Automated assertion (`5% < masked < 99.5%`) in the test-generation pipeline verifying exact token masking (49.4%–94.6% masked depending on stage) alongside Unsloth's automatic removal of truncated label-empty samples |
| **Optimization & Precision** | `adamw_8bit`, cosine learning-rate schedule ($\text{lr} = 2 \times 10^{-4}$), `fp16` precision, effective batch size of `16` (or `8` on compact datasets), and Unsloth gradient checkpointing + double buffering on a single Tesla T4 |
| **Checkpoint Selection & Guards** | Validation evaluated every 25–50 steps; test-generation pipeline enforces `load_best_model_at_end=True` (lowest `eval_loss`), `weight_decay=0.05`, `max_seq_length=4096`, and a custom `LoopStop` `StoppingCriteria` at inference |
| **Zero-Leakage Splitting** | Strict **repository-level** train/validation/test splits across datasets so evaluation always measures generalization to unseen codebases |

---

## 4. Code Analysis Agent (`stage1` – `stage4`)

The Code Analysis agent decomposes repository understanding into four sequential stages, allowing downstream stages to leverage compact upstream context (for example, feeding the Stage 1 architecture summary into Stage 2 dependency triage).

### 4.1 Stage 1 — Architecture & Business Domain Profiling (`stage1`)

* **Design Thinking:** Because no public dataset maps raw repository structures to structured architectural profiles, we built a **teacher-distillation pipeline** using `Qwen2.5-Coder-7B-Instruct` over permissive-license GitHub projects (Spring Boot, FastAPI, Express; 20–600 stars, non-forks).
* **Multi-Granularity Context Augmentation:** Rather than feeding entire repositories, a static pre-processor constructs a compact `[CONTEXT_PACK]` containing language distributions, depth-3 directory trees (up to 40 paths), configuration snippets (first 700 characters of `pom.xml`, `pyproject.toml`, `package.json`, `docker-compose.yml`), and AST class/function skeletons. Each training repository is rendered at three skeleton granularities so the 3B student learns to infer architecture robustly even from sparse cues.
* **Training & Validation:** Trained for 2 epochs (batch $2 \times 4$, $\text{lr} = 2 \times 10^{-4}$, $\alpha = 16$) in **583.7 seconds**, converging to a mean training loss of **`0.0937`**. End-to-end validation on a FastAPI project produced a clean, schema-compliant JSON object containing all 7 required keys (`languages`, `frameworks`, `architecture_style`, `services`, `business_domain`, `entry_points`, `confidence`).

### 4.2 Stage 2 — Dependency & Dead-Code Triage (`stage2`)

* **Design Thinking:** Static dead-code tools notoriously produce false positives on reflection-loaded or runtime-invoked libraries (such as `uvicorn`, `lombok`, or `mapstruct-processor`). We engineered a hybrid static-plus-SLM dataset combining `vulture` orphan detection with controlled injection of truly unused dependencies alongside protected runtime dependencies.
* **Dataset & Training:** Repository-split dataset (140 train / 16 validation / 14 test), trained for 3 epochs (batch $2 \times 4$, $\text{lr} = 2 \times 10^{-4}$, $\alpha = 16$).
* **Result:** On the held-out test set ($n = 14$), fine-tuning raised strict raw JSON compliance from **`0%` to `100%`** and achieved **`100%` exact dependency-name accuracy**.

### 4.3 Stage 3 — Security Vulnerability Verification & Patching (`stage3`)

* **Design Thinking:** To teach a 3B model to generate real, surgical security patches instead of generic prose recommendations, we designed a streaming, resumable extraction pipeline over **`starsofchance/CVEfixes_v1.0.8`** targeting Java, Python, and JavaScript commits with focused diffs ($\le 20$ lines) and bounded code windows.
* **Dataset & Training:** **2,074 effective training examples** (with automatic filtering of truncated sequences), 260 validation, and 260 test examples; trained with $\alpha = 32$, batch $2 \times 8$, 2 epochs (260 steps) in ~75 minutes. Training and validation loss converged smoothly from `0.241 / 0.256` (step 50) to **`0.173 / 0.239`** (step 260).
* **Qualitative & Quantitative Impact:** Out of the box, the base 3B model wrapped responses in Markdown fences, hallucinated placeholder CVE/VDB identifiers (`CVE-2021-XXXX`, `VDB-217557`), invented `blast_radius` labels, and wrote generic English advice (`"Update to version 5.3.9..."`) instead of code patches. Fine-tuning transformed it into a disciplined patch-synthesis agent:

| Metric ($n = 100$ held-out test examples) | Base `Qwen2.5-Coder-3B` | Fine-Tuned `stage3` LoRA | Gain |
| :--- | :---: | :---: | :---: |
| **Strict JSON (zero fences/wrapper)** | 0.0% | **95.0%** | +95.0 pts |
| **Full 7-Key Schema Compliance** | 93.0% | **95.0%** | +2.0 pts |
| **Exact CWE Grounding (`issue_id`)** | 5.0% | **95.0%** | +90.0 pts |
| **Severity Alignment** | 89.0% | **95.0%** | +6.0 pts |
| **Risk Alignment** | 30.0% | **95.0%** | +65.0 pts |
| **`needs_human` Routing Match** | 86.0% | **95.0%** | +9.0 pts |
| **Valid Unified Diff (`@@` + `+/-`)** | 0.0% | **95.0%** | +95.0 pts |
| **Mean Patch Similarity vs. Real Fix** | 2.3% | **31.6%** | **$13.7\times$** |

### 4.4 Stage 4 — OpenAPI Endpoint Contract Extraction (`stage4`)

* **Design Thinking:** Rather than asking an LLM to guess API contracts from whole files, an AST extractor isolates each HTTP route handler alongside its referenced Pydantic models / DTOs (`[ROUTE_CODE]` + `[REFERENCED_DTOS]`), pairing them with normalized 6-key OpenAPI JSON targets (`verb`, `path`, `summary`, `params`, `request_body`, `responses`).
* **Dataset & Training:** Strictly repository-split corpus covering **119 repositories** (1,231 train across 94 repos / 142 validation across 12 repos / 98 test across 13 repos). Trained with Unsloth sequence packing for 2 epochs in **704 seconds (~11.7 minutes)**, converging to a training loss of **`0.0346`** and validation loss of **`0.0042`**.
* **Result:** In head-to-head comparison ($n = 30$), strict JSON compliance jumped from **`13.3%` to `100%`**, with **`100%` exact HTTP verb and path extraction**.

### 4.5 Cross-Stage Code Analysis Summary

| Adapter | Eval Samples | Strict JSON (Base $\rightarrow$ Fine-Tuned) | Key Domain Accuracy (Fine-Tuned) |
| :--- | :---: | :---: | :--- |
| `stage2` | 14 | 0.0% $\rightarrow$ **100.0%** | **100.0%** exact dependency identification |
| `stage3` | 100 | 0.0% $\rightarrow$ **95.0%** | **95.0%** valid unified diffs; **95.0%** CWE/severity/risk match |
| `stage4` | 30 | 13.3% $\rightarrow$ **100.0%** | **100.0%** exact HTTP verb & route path |

---

## 5. Test Generation Agent (`t1` – `t4`)

### 5.1 Single-Source Multi-Task Dataset Architecture

A key engineering innovation in the Test Generation agent is **Single-Source Multi-Task Derivation**. Starting from one clean, deduplicated, repository-split Python and Java corpus (`kaggle-t2-v4-clean` — 1,137 train / 137 validation / 156 test pairs with zero repository overlap), four deterministic AST and regex builders automatically synthesize training datasets for all four lifecycle stages without manual annotation:

| Stage | Deterministic Synthesis Strategy | Input Contract | Target Output |
| :--- | :--- | :--- | :--- |
| **`t1` (Plan)** | Parses existing `pytest` / `JUnit 5` functions via Python `ast` and Java brace-span matching, categorizing each scenario (`happy`, `edge`, `error`) and extracting its primary assertion | `[FOCAL_CODE]` | Strict JSON list of test scenarios (up to 12) |
| **`t2` (Generate)** | Pairs focal implementation code and source filename directly with the verified ground-truth test file | `[FOCAL_CODE]` + `[CONTEXT]` | Complete unit-test file |
| **`t3` (Triage)** | Applies controlled AST fault injection on passing Python tests—mutating an expected constant (`test_bug`) or removing an active import (`env_issue`)—and synthesizes the matching `pytest` traceback | `[FOCAL_CODE]` + `[TEST]` + `[TRACEBACK]` | Strict JSON diagnosis (`cause`, `explanation`, line-level `fix`, `needs_human`) |
| **`t4` (Gap Fill)** | Deterministically holds out the middle test function/method from multi-test suites ($\ge 3$ tests) to simulate a realistic coverage gap | `[FOCAL_CODE]` + `[EXISTING_TESTS]` + `[GAP]` | Raw code of the missing test case |

### 5.2 Unified Training Pipeline & Convergence

All four adapters were trained sequentially in a single reproducible **218-minute** Kaggle T4 run (`max_seq_length=4096`, $r=16$, $\alpha=16$, batch $1 \times 16$, 2 epochs, `train_on_responses_only`, and automatic best-checkpoint saving on `eval_loss`):

| Adapter | Train / Val Examples | Median / Max Tokens | Prompt Tokens Masked | Best Validation Loss | Training Steps |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`t1`** | 888 / 121 | 1,092 / 4,006 | 76.2% | **0.562** | 112 |
| **`t2`** | 1,081 / 137 | 1,617 / 3,976 | 49.4% | **0.417** | 136 |
| **`t3`** | 623 / 109 | 1,826 / 4,031 | 94.6% | **0.025** | 78 |
| **`t4`** | 637 / 82 | 1,932 / 3,982 | 88.8% | **0.265** | 80 |

### 5.3 Benchmark Results & Hybrid Routing Design

Evaluating every stage head-to-head against the untuned backbone guided a clean, evidence-based deployment architecture:

| Stage | Samples | Evaluation Metric | Base `Qwen2.5-Coder-3B` | Deployed DevMind Configuration |
| :--- | :---: | :--- | :---: | :--- |
| **`t1` (Plan)** | 30 | Clean JSON scenario parse | 0.0% | **96.7%** (`t1` LoRA adapter) |
| **`t2` (Generate)** | 30 | Clean syntactic parse | 80.0% | **80.0%** (Base 3B backbone + fence stripping & AST check) |
| **`t3` (Triage)** | 40 | Exact root-cause classification | 0.0% | **97.5%** (`t3` LoRA adapter) |
| **`t4` (Gap Fill)** | 30 | Raw code parse (zero fences) | 0.0% | **100.0%** (`t4` LoRA adapter) |

**Why Hybrid Routing Works So Well Here:**

* **Structured & Surgical Stages (`t1`, `t3`, `t4`) Thrive on LoRA Specialization:** Fine-tuning eliminated conversational formatting wrappers and aligned the 3B model tightly to DevMind's schemas—lifting `t1` clean JSON parsing from `0%` to **`96.7%`**, `t3` root-cause accuracy from `0%` to **`97.5%`**, and `t4` raw drop-in test code generation from `0%` to **`100%`**.
* **Open-Ended Full-File Generation (`t2`) Leverages the Base Backbone:** Benchmark evaluation showed that `Qwen2.5-Coder-3B-Instruct` already exhibits strong broad-context coding fluency for full-file synthesis (`83.3%` clean parse on Java and `69.7%` on Python once Markdown fences are stripped). Rather than forcing unnecessary specialization on open-ended generation, DevMind's router keeps the base model active for `t2` paired with deterministic fence stripping, AST/brace syntax verification, and `LoopStop` generation guardrails—while keeping the `t2` LoRA slot pluggable for future domain-specific test-suite adapters.

---

## 6. Serving, Orchestration & Reproducibility

DevMind's architecture was designed from day one for practical, low-cost deployment and frictionless engineering handoff:

1. **Single-Backbone Multi-Adapter Serving:** Production serving loads one quantized `Qwen/Qwen2.5-Coder-3B-Instruct` instance alongside lightweight ~115 MB LoRA adapter directories (`stage1`–`stage4`, `t1`, `t3`, `t4`), enabling sub-second adapter switching and optional GGUF (`Q4_K_M`) export for CPU/edge environments.
2. **Deterministic Contract Enforcement:** All LangGraph nodes invoke the SLM with `temperature=0` (`do_sample=False`), exact stage system prompts, structured section headers (`[STAGE X]`), and Pydantic schema validation to guarantee reliable machine-to-machine handoffs between agents.
3. **Reproducible Training Artifacts:** Both agent families are backed by self-contained Kaggle notebooks (`code-analysis-fine-tuning.ipynb` for Code Analysis and `notebook224fdc0034.ipynb` for Test Generation) and versioned Kaggle datasets (`slm-stage3-sft-v2`, `slm-stages-2-4`, `kaggle-t2-v4-clean`), enabling any engineer to reproduce or extend an adapter on free-tier T4 hardware.