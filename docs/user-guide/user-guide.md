# AI Evaluation Hub User Guide

This guide is for product and evaluation users. It shows how to prepare data, run an evaluation, and understand the result without requiring technical experience.

The screenshots use safe illustrative states. They intentionally omit account details, API keys, endpoints, and source-document content. They were taken from an earlier version, so the navigation, the benchmark pages, and some forms now look different from what you see; the text describes the current screens.

## Quick Start

**Goal:** run a small evaluation of answers that are already in your dataset.

### 1. Sign in or create an account

Open the sign-in page, enter your work email and password, then select **Sign in**. New users can select **Create an account** and use the same form to create their workspace.

![Sign-in screen with email and password fields](assets/user-guide/sign-in.jpg)

### 2. Add a provider connection

Open **Settings** from the left navigation. Under **Provider connections**, select the connection type, add the requested details, and select **Save connection**. An OpenAI-compatible connection is checked by listing its models before it is saved. OpenAI and Anthropic keys are saved as entered and are first used when a run or generation job calls the provider.

- Choose **OpenAI** or **Anthropic** for a standard provider key.
- Choose **OpenAI-compatible** for another compatible service. Give it a clear name and base URL; its key may be optional.

> **Local and self-hosted models.** For security, the hub refuses base URLs and live endpoints that resolve to a private, loopback, or LAN address, such as `http://localhost:11434/v1` (Ollama), `http://host.docker.internal:11434/v1`, or `http://192.168.1.20:8000/v1`. The error names the host and the `ALLOW_PRIVATE_ENDPOINTS` setting. To use such a service, the person running the hub sets `ALLOW_PRIVATE_ENDPOINTS=true` in `.env` and restarts it; do this only on a machine you trust. From the Docker deployment, a service on the host computer is reached at `host.docker.internal`, not `localhost`.

![Blank provider connection form in Settings](assets/user-guide/settings.jpg)

> **Keep it safe.** Treat an API key like a password: never put it in a dataset, report, screenshot, or shared message. Your provider may charge for model and embedding requests, so start with a small dataset and a single metric.

### 3. Upload a small dataset

Open **Datasets** and drop a CSV, JSON, or JSONL file on the upload area (or click it to browse). Each file gets an editable dataset name; select **Upload**. Columns whose names match a field (for example `input` or `actual_output`) are mapped for you; select **Map** to check or change the mapping:

| Your column contains | Map it as |
| --- | --- |
| The question or prompt | **Input** |
| The answer produced by your product | **Actual output** |
| The ideal/reference answer | **Expected output** |
| The passages your retriever returned for this question | **Retrieval contexts** |
| Known-true reference facts the answer must not contradict | **Trusted context** |

For this first evaluation, include at least **Input** and **Actual output**. Add the others when a metric needs them: Faithfulness, Context Relevancy, Context Precision, Context Recall, Contextual Relevancy, and Noise Sensitivity read **Retrieval contexts**; Hallucination reads **Trusted context**, or **Retrieval contexts** when no trusted context is mapped; reference-based metrics such as Context Recall, Factual Correctness, Exact Match, and Semantic Similarity read **Expected output**. A column named `contexts` is mapped as Retrieval contexts.

![Datasets screen with upload area and dataset list](assets/user-guide/datasets.jpg)

### 4. Build and launch an evaluation

Open **Runs** and select **New evaluation**.

1. Select the dataset.
2. Select one metric. The wizard only enables metrics that your mappings can support.
3. Choose **Dataset answers** as the answer source.
4. Give the run a name, select an LLM connection and model, then select **Launch evaluation**. The model list only suggests IDs: type any model ID your provider accepts and select **Use “…”**.

![New evaluation wizard showing dataset, metrics, answer source, and judge selection](assets/user-guide/new-evaluation.jpg)

### 5. Open the completed result

After launch, the run's report opens and shows its progress; you can also find the run under **Runs**. When it is **Completed**, the report gives you per-metric scores, per-row evidence, and export options.

That is your first success: a repeatable, named evaluation run whose evidence you can inspect and share.

---

## Advanced Reference

Use this section when you need a specific screen or task.

| If you want to… | Go to… |
| --- | --- |
| Sign in, create an account, or switch to registration | **Sign in** / **Create account** |
| Upload, map, or remove evaluation data | **Datasets** |
| Turn documents into question-and-answer records | **Datasets** → **Generate from documents** |
| Start, monitor, cancel, or open an evaluation | **Runs** |
| Configure evaluation inputs, metrics, and answer sources | **Runs** → **New evaluation** |
| Inspect scores, row evidence, and exports, or delete a run | Open a run from **Runs** |
| Compare provider-published model scores | **Public benchmarks** |
| See benchmark results run outside the hub | **Private benchmarks** |
| Manage provider connections and workspace members | **Settings** |

### Sign in and registration

Use **Sign in** when you already have an account. Use **Create an account** if you are new; registration creates a workspace for you. Passwords must be at least eight characters. Use **Sign out** in the left navigation when you finish on a shared device.

![Create-account screen](assets/user-guide/register.jpg)

### Datasets: upload and map records

The **Datasets** screen is the starting point for evaluations. You can upload CSV, JSON, or JSONL files of up to 5,000 rows and 50 MiB each; drop several files or a whole folder at once. A JSON file must hold an array of records.

- Give each dataset a name that explains its purpose, such as `Support answers — July sample`.
- Review the small preview, then map its columns to the meanings above. Agent and conversation datasets also have **Agent trace**, **Tools called**, **Expected tools**, **Turns**, and related fields.
- A mapping needs **Input**, or **Turns** for a conversation dataset. The metrics and answer modes available later depend on the fields you mapped.
- Select **Delete** only when the dataset is no longer needed; it removes the dataset from this workspace. A dataset that runs still use cannot be deleted: open each of those runs from **Runs** and select **Delete** first.

Use a small, non-sensitive sample first. Do not upload customer conversations, credentials, private documents, or personal data unless your organization has approved sharing that material with the selected provider.

### Generate a dataset from documents

From **Datasets**, select **Generate from documents** to create question-and-answer records from source files. You can add PDF, DOCX, TXT, Markdown, or HTML files of up to 20 MiB each, and use up to 10 documents in one job.

![Generate from documents screen before files are added](assets/user-guide/generate-from-documents.jpg)

1. Under **Source documents**, add the documents and tick the ones to use.
2. Under **Configure generation**, name the job and choose **Per chunk** for several focused questions, or **Whole document** for broader questions.
3. Choose the number of records (at most the selected chunks × questions per chunk, and never more than 5,000), an optional language, and the LLM connection and model.
4. Select **Generate**. The page shows progress; the **Generation jobs** list lets you view progress or cancel a pending or running job.
5. When it completes, review the records. You can edit a question, answer, or context, and delete or restore a record; each change is saved when you leave the field. Then select **Download CSV** and upload that file on the **Datasets** page to use the records as a dataset.

> **Source-data note.** Generation sends document content to the provider connection you choose. Use only documents that are appropriate to share with that provider, and keep the first job small to understand possible provider charges.

### Runs and evaluation reports

The **Runs** screen lists each evaluation and its status. Select **New evaluation** to start another one. Pending and running evaluations can be cancelled. To delete a run and its results, open it and select **Delete**; a running evaluation must finish or be cancelled first.

![Runs screen in its empty state](assets/user-guide/runs.jpg)

Open a completed run to view its report. The report lets you:

- Read each metric's mean, median, and pass rate.
- Compare metric scores and their score distribution.
- Sort rows by metric, or show only failures.
- Expand a row to inspect its input, actual answer, contexts, reasons, errors, and latency.
- Export the result as an HTML report, CSV, or JSON.

Use a report to find patterns, not only a single headline score. For example, inspect failed rows before changing a prompt, retrieval setup, or model.

### New evaluation: choosing metrics and answer sources

The evaluation wizard uses four steps: dataset, metrics, answer source, and judge/launch.

**Metrics.** Select one or more metrics, or a **Recommended** set. A disabled metric needs a field that is not mapped in the selected dataset; the wizard shows which field is missing. Select its information button to read what it measures. Two metrics need an embedding model: Answer Relevancy (Ragas), which also uses the judge, and Semantic Similarity, which uses only the embedding model. For them, choose an OpenAI or OpenAI-compatible **Embedding connection** and model when the wizard asks.

**Dataset answers.** Choose this when each record already has an `actual_output` field. It is the simplest way to evaluate a saved set of answers.

**Live endpoint.** Choose this when the hub should call your application for each input. Provide the endpoint URL, HTTP method, optional headers (JSON), a JSON request body, and the JSONPath that identifies the answer in the response (for example, `$.answer`). Headers are encrypted before they are stored. Test with a non-sensitive endpoint and data first, and do not place customer data in headers or the request body. Endpoints on private or local addresses need `ALLOW_PRIVATE_ENDPOINTS=true` on the server, as described under [Add a provider connection](#2-add-a-provider-connection).

The request body is a template. These placeholders are filled from each dataset record:

| Placeholder | Filled with |
| --- | --- |
| `{{input}}` | The record's input; for a conversation, its first user message |
| `{{expected_output}}` | The reference answer |
| `{{retrieval_contexts}}` (or `{{contexts}}`) | The record's retrieval contexts, as a list |
| `{{context}}` | The record's trusted context, as a list |
| `{{turns}}` | For a conversation, its turns (each with `role` and `content`) |
| `{{chatbot_role}}` | For a conversation, its chatbot role |

A value that is exactly one placeholder, such as `"{{turns}}"`, is sent as JSON (a list stays a list); a placeholder inside longer text is inserted as text.

For live conversations, map the starting **Turns** in your dataset. The default body `{"input":"{{input}}"}` sends only the first user message, so change it to send the turns, for example `{"messages":"{{turns}}"}`. A final assistant reply in the dataset is not sent to the endpoint, because the live answer replaces it. With only an answer in the response, the hub replaces that final reply or appends a reply after a user or tool message. Metrics that read each assistant turn's retrieval or tool calls (the four Turn RAG metrics, Goal Accuracy, Conversation Tool Correctness, MCP Task Completion and Multi-turn MCP Use) need **Turns JSONPath** (for example, `$.turns`) set to the full returned conversation, so they score what your system did rather than the dataset's history. Each assistant turn must include its own `retrieval_context` or `tools_called`.

**Judge and launch.** Name the run, then choose the **LLM connection** and **LLM model** that will judge the answers and launch it. The model list suggests common IDs; you can type any model ID your provider accepts. Metrics that need no judge (such as Exact Match or Tool Correctness) skip this choice. The run uses the selected provider, so its requests can incur provider charges.

### Public benchmarks: browse provider-published evidence

**Public benchmarks** is a reference catalog of provider-published scores, each linked to its first-party source. It does not run your data.

![Public benchmarks page in an earlier version, titled Model benchmarks, with view buttons, a provider filter, a model search, and scores in a single table](assets/user-guide/model-benchmarks.jpg)

- Switch among **Text & Code**, **Multimodal**, and **Specs & Pricing**.
- Choose current or older models, filter by tier or provider, or search the full model name.
- Read each benchmark's leaderboard, which ranks models by their score.
- Select the information button beside a benchmark to read what it measures and its limitations.
- Select a model or a score to open its source, method, setup, and verification details.

Compare models within the published setup. A score from one benchmark or provider announcement is useful evidence, but it is not a guarantee of performance on your own data.

### Private benchmarks: results run outside the hub

**Private benchmarks** shows benchmark results that were run outside the hub, on the team's own setups, and checked into the repository with the application. It is a fixed catalog: every signed-in user sees the same results, it is not your run history, and your evaluation runs never appear in it. Each result names its run configuration and is shown beside the public score for the same model and benchmark, so you can see how a self-run setup compares with the published number.

- Switch between **Text & Code** and **Multimodal**, filter by models, tier, or provider, or search a model or configuration.
- Select a score to open its configuration (precision, engine, harness, setup, notes) and the public score with its source.

### Settings: connections and members

In **Settings**, use **Provider connections** to add or remove the connections used for generation and judging. Connection keys are encrypted before persistent storage, but you should still share access carefully and remove unused connections. Each workspace can have one OpenAI and one Anthropic connection, and several OpenAI-compatible ones.

Use **Members** to give an existing user access to the workspace. Enter their registered email address, choose **Member** or **Owner**, and select **Add member**. Owners can manage workspace access; assign that role only to people who need it.

---

## A simple, safe working pattern

1. Start with a small, non-sensitive dataset.
2. Use one metric and one provider model.
3. Inspect failed rows and improve the underlying product or data.
4. Run the same named evaluation again to compare the change.
5. Export only the result information that is safe to share.

This keeps early evaluations understandable, limits provider cost, and makes improvements easier to verify.
