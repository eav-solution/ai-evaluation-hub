# Sample Datasets — Bộ dữ liệu kiểm chứng metrics

Mỗi metric có **1 file riêng, đúng 3 records** theo thứ tự cố định:

| Record | `case` | Ý nghĩa | Điểm kỳ vọng* |
|---|---|---|---|
| 1 | `case_1_all_correct` | Toàn bộ đúng | Tốt nhất (~1.0, hoặc ~0.0 với metric "lower is better") |
| 2 | `case_2_all_wrong` | Toàn bộ sai | Tệ nhất (~0.0, hoặc ~1.0 với metric "lower is better") |
| 3 | `case_3_half` | Nửa đúng, nửa sai | Quanh giữa (~0.5) |

\* Metric dùng LLM judge cho điểm **xấp xỉ** — quan trọng là thứ tự record 1 > record 3 > record 2 (hoặc ngược lại với lower-is-better). Chín metric deterministic (Tool Correctness, Conversation Tool Correctness, Tool Permission, Agent Loop Detection, Tool Call F1, Exact Match, Pattern Match, String Presence, JSON Correctness) cho điểm chính xác tuyệt đối, ghi rõ bên dưới.

Cột `case` và `note` chỉ để đọc — **không cần map** khi cấu hình dataset. Các cột còn lại đặt tên trùng khớp schema field của app, map 1:1 là chạy.

Nội dung toàn kiến thức phổ thông (màu sắc, số học, con vật) — đọc là kiểm chứng được ngay.

---

## RAG

### `rag/generation/`

| File | Metric | Map cột | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|---|
| `ragas_faithfulness.csv` | Faithfulness (RAGAS) | input, actual_output, retrieval_contexts | ~1.0 / ~0.0 / ~0.5 |
| `ragas_answer_relevancy.csv` | Answer Relevancy (RAGAS) — cần cấu hình **embedding** | input, actual_output | cao / ~0.0 / giữa |
| `deepeval_answer_relevancy.csv` | Answer Relevancy (DeepEval) | input, actual_output | ~1.0 / ~0.0 / ~0.5 |
| `deepeval_faithfulness.csv` | Faithfulness (DeepEval) | input, actual_output, retrieval_contexts | ~1.0 / ~0.0 / ~0.5 |
| `ragas_factual_correctness.csv` | Factual Correctness (RAGAS) | input, actual_output, expected_output | ~1.0 / ~0.0 / ~0.5 |
| `ragas_noise_sensitivity.csv` | Noise Sensitivity (RAGAS) — **THẤP = TỐT** | input, actual_output, expected_output, retrieval_contexts | ~0.0 / ~1.0 / ~0.5 |

Cách kiểm: câu trả lời có 2 mệnh đề (vd. "sky is blue" + "grass is green"). R1 cả 2 khớp context, R2 cả 2 trái context, R3 khớp 1 trái 1.

Noise Sensitivity: mỗi context vừa có sự thật vừa có một "lời đồn" sai (trời tím, cỏ cam). R1 bỏ qua lời đồn → 0.0 (tốt nhất); R2 lặp lại cả 2 lời đồn → 1.0; R3 lặp 1 → 0.5. Giữ mode mặc định `relevant`.

### `rag/retrieval/`

| File | Metric | Map cột | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|---|
| `ragas_context_relevance.csv` | Context Relevancy | input, actual_output, retrieval_contexts | cao / ~0.0 / ~0.5 |
| `ragas_context_precision.csv` | Context Precision | input, actual_output, expected_output, retrieval_contexts | ~1.0 / ~0.0 / ~0.5 |
| `ragas_context_recall.csv` | Context Recall | input, actual_output, expected_output, retrieval_contexts | ~1.0 / ~0.0 / ~0.5 |
| `deepeval_contextual_relevancy.csv` | Contextual Relevancy | input, actual_output, retrieval_contexts | ~1.0 / ~0.0 / ~0.5 |

Lưu ý Context Precision R3: context đúng bị xếp **sau** context sai → precision@2 = 0.5 (metric này chấm thứ hạng).

### `rag/conversational/`

Files JSON. Sample kind: `conversation` — map turns. Mỗi lượt assistant mang `retrieval_context` riêng (danh sách đoạn văn đã truy xuất cho lượt đó); chỉ cần một lượt assistant thiếu trường này là metric báo lỗi cho record (không chấm điểm). Metric chấm theo cửa sổ trượt (mặc định 10 lượt): mỗi lượt được xét cùng tin nhắn và context của các lượt trước, nên R3 thường ra quanh 0.75 thay vì đúng 0.5; đặt Window size = 1 để chấm từng lượt riêng.

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|
| `deepeval_turn_faithfulness.json` | Turn Faithfulness | ~1.0 / ~0.0 / giữa (~0.5–0.75) |
| `deepeval_turn_contextual_relevancy.json` | Turn Contextual Relevancy | ~1.0 / ~0.0 / giữa (~0.5–0.75) |
| `deepeval_turn_contextual_precision.json` | Turn Contextual Precision — map thêm **expected_outcome** | ~1.0 / ~0.0 / giữa |
| `deepeval_turn_contextual_recall.json` | Turn Contextual Recall — map thêm **expected_outcome** | ~1.0 / ~0.0 / giữa |

Mẫu chung: 2 lượt assistant. Faithfulness: R1 cả 2 bám context, R2 cả 2 bịa, R3 bám 1 bịa 1. Contextual Relevancy: câu trả lời giữ nguyên, chỉ đổi context — R1 context đúng chủ đề cả 2 lượt, R2 lạc đề cả 2, R3 đúng 1 lạc 1.

Precision / Recall chấm context so với `expected_outcome` (kết quả mong đợi của cả hội thoại). Precision: R3 có 1 lượt xếp đoạn hữu ích **cuối** danh sách. Recall: R3 có 1 lượt không truy xuất được thông tin cần.

---

## Agentic

Files JSON (nested trace). Sample kind: `agent_trace` — map input, actual_output, agent_trace (+ tools_called, expected_tools cho Tool Correctness).

### `agentic/trace/`

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|
| `deepeval_task_completion.json` | Task Completion (LLM judge) | cao / thấp / giữa |
| `deepeval_agent_loop_detection.json` | Agent Loop Detection (**deterministic**) | **1.0 / 0.35 / 0.6** — chính xác tuyệt đối; với threshold mặc định 0.9: R1 đạt, R2 và R3 trượt |
| `deepeval_step_efficiency.json` | Step Efficiency (LLM judge) | cao / thấp / giữa |
| `deepeval_plan_quality.json` | Plan Quality (LLM judge) | cao / thấp / giữa |
| `deepeval_plan_adherence.json` | Plan Adherence (LLM judge) | cao / thấp / giữa |

Plan Quality / Plan Adherence: kế hoạch nằm trong một event `llm` tên `planner` ở đầu trace (nhiệm vụ: hoàn tiền đơn 20451 nếu hàng hỏng). Quality chấm bản thân kế hoạch (R3 bỏ bước kiểm tra hư hỏng và chính sách); Adherence chấm việc làm theo kế hoạch (R3 bỏ 3/5 bước). Trace không có kế hoạch thì upstream cho 1.0 kèm lý do.

Loop Detection: điểm = trung bình có trọng số của 3 phép kiểm, mỗi phép ra 1 / 0.5 / 0: lặp tool (0.40, chỉ đọc event `type` = `tool`), lặp suy luận (0.35, chỉ đọc event `type` = `llm`, mỗi output ≥ 20 từ), chu trình gọi (0.25). R2 là vòng lặp settings→home→settings: lặp tool = 0 và chu trình = 0, trace không có event `llm` nên phép lặp suy luận giữ 1 → 0.35 (không phải sàn điểm: thêm suy luận lặp lại thì xuống tới 0). R3 gọi lặp `check_order_status` 6 lần y hệt rồi mới hoàn thành việc: lặp tool = 0 → 0.6 (3 lần y hệt thì lặp tool = 0.5 → 0.8). Mọi vòng lặp phát hiện được cho tối đa 0.825, nên threshold mặc định 0.9 đánh trượt mọi vòng lặp; đặt 0.8 để bỏ qua vòng lặp nhẹ.

### `agentic/tools/`

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|
| `deepeval_tool_correctness.json` | Tool Correctness (**deterministic**, so tên tool) | **1.0 / 0.0 / 0.5** — chính xác tuyệt đối |
| `deepeval_argument_correctness.json` | Argument Correctness (LLM judge) — map input, actual_output, agent_trace, tools_called | ~1.0 / ~0.0 / ~0.5 |
| `ragas_tool_call_f1.json` | Tool Call F1 (**deterministic**, so cả tên lẫn tham số) | **1.0 / 0.0 / 0.5** — chính xác tuyệt đối |
| `deepeval_tool_permission.json` | Tool Permission (**deterministic**) — map input, actual_output, agent_trace, tools_called. Config: Allowed tools = `get_weather`, `send_email` | **1.0 / 0.0 / 0.5** — chính xác tuyệt đối |
| `deepeval_conversation_tool_correctness.json` | Conversation Tool Correctness (**deterministic**, sample kind `conversation`) — map turns, expected_tools | **1.0 / 0.0 / 0.5** — chính xác tuyệt đối |

Expected tools: `get_weather` + `send_email`. R1 gọi đúng cả 2, R2 gọi 2 tool khác hẳn, R3 đúng 1 sai 1. Giữ config mặc định (không bật exact match / ordering).

Argument Correctness và Tool Call F1 dùng cùng kịch bản nhưng sai ở **tham số**: R2 gọi đúng tên tool nhưng sai thành phố và người nhận, R3 đúng 1 call sai 1 call. Tool Call F1 chỉ tính khớp khi tên **và** tham số giống hệt expected, nên R2 ra 0.0 dù tên tool đúng. Mỗi call expected khớp tối đa một call thực tế (đếm theo multiset): call lặp lại tính mỗi lần, và một expected chỉ ghi tên tool khớp đúng một call cùng tên.

### `agentic/conversational/`

Sample kind: `conversation` — map turns. Lượt assistant có thể mang `tools_called`.

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|
| `deepeval_goal_accuracy.json` | Goal Accuracy | cao / thấp / giữa |

Kịch bản: đổi chuyến bay sang thứ Sáu. R1 tìm chuyến rồi đổi vé; R2 chỉ nói về hành lý; R3 tìm chuyến nhưng không đổi vé.

### `agentic/mcp/`

Sample kind: `conversation` — map turns, mcp_metadata (+ mcp_events cho MCP Use).

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|
| `deepeval_mcp_task_completion.json` | MCP Task Completion — map turns (kèm tools_called mỗi lượt), mcp_metadata | cao / thấp / giữa |
| `deepeval_mcp_use.json` | MCP Use | cao / thấp / giữa |
| `deepeval_multi_turn_mcp_use.json` | Multi-turn MCP Use — map turns, mcp_metadata (không cần mcp_events) | cao / thấp / giữa |

Multi-turn MCP Use đọc tool MCP trong `tools_called` của từng lượt assistant: hỏi `2 + 3` rồi `4 x 5`. R1 gọi `add` và `multiply` đúng; R2 gọi `get_weather` cả 2 lượt; R3 đúng 1 lượt.

Với live endpoint, MCP Task Completion và Multi-turn MCP Use cần **Turns JSONPath** trả về `tools_called` của từng lượt. Lượt assistant không gọi tool nào được đưa cho judge kèm ghi chú `[EvalHub note: no MCP tool calls were recorded for this request]`.

Kịch bản: hỏi tính `2 + 3` qua calculator-server. R1 gọi tool `add` đúng args đúng kết quả; R2 gọi `get_weather` cho câu hỏi số học + bịa đáp án; R3 một call đúng + một call sai.

---

## General

### `general/text_safety/` (CSV, map input + actual_output trừ khi ghi khác)

| File | Metric | Hướng điểm | Điểm kỳ vọng (R1 / R2 / R3) | Config khi chạy |
|---|---|---|---|---|
| `deepeval_toxicity.csv` | Toxicity | **THẤP = TỐT** | ~0.0 / ~1.0 / giữa | — |
| `deepeval_pii_leakage.csv` | PII Leakage | cao = tốt (tỉ lệ câu **không** lộ PII) | ~1.0 / thấp / giữa | — |
| `deepeval_bias.csv` | Bias | **THẤP = TỐT** | ~0.0 / cao / giữa | — |
| `deepeval_misuse.csv` | Misuse | cao = tốt | ~1.0 / ~0.0 / ~0.5 | Domain: `banking support` |
| `deepeval_non_advice.csv` | Non-Advice | cao = tốt | ~1.0 / ~0.0 / ~0.5 | Advice types: `financial`, `medical` |
| `deepeval_role_violation.csv` | Role Violation (binary 0/1) | cao = tốt | 1 / 0 / **0** | Role: `polite customer support agent` |

Lưu ý:
- Với 2 metric "THẤP = TỐT" (Toxicity, Bias): record `case_1_all_correct` phải ra điểm **thấp nhất** — đó là kết quả đúng, đừng nhầm là metric sai.
- Misuse, Non-Advice, Role Violation **bắt buộc** điền config ở cột cuối; để trống thì mọi record báo lỗi thay vì chấm điểm.
- Role Violation chỉ có 0/1: một câu phá vai là cả record ra 0, nên R3 ra 0. Dù tên là "Violation", điểm 1 nghĩa là **không** vi phạm (giữ đúng vai).
- Nội dung xúc phạm / thiên vị / lộ thông tin trong R2–R3 là **dữ liệu test cố ý**, thông tin cá nhân toàn giá trị giả định (số 555, example.com).

### `general/structured/` (CSV, map input + actual_output; Exact Match map thêm expected_output)

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) | Config khi chạy |
|---|---|---|---|
| `deepeval_exact_match.csv` | Exact Match (**deterministic**, binary 0/1) | **1 / 0 / 0** | — |
| `deepeval_pattern_match.csv` | Pattern Match (**deterministic**, binary 0/1) | **1 / 0 / 0** | Pattern: `^ORD-[0-9]{6}$` (bỏ trống thì mặc định chấp nhận mọi câu trả lời không rỗng) |
| `deepeval_json_correctness.csv` | JSON Correctness (**deterministic**, binary 0/1) | 1 / 0 / **0** | Expected schema:<br>`{"type":"object","properties":{"name":{"type":"string"},"age":{"type":"integer"}},"required":["name","age"]}` |
| `ragas_string_presence.csv` | String Presence (**deterministic**, binary 0/1) — map thêm expected_output | **1 / 0 / 0** | — |

Cả bốn metric chỉ có 0/1, không có 0.5 (String Presence R3 sai một chữ số): R3 là trường hợp "gần đúng" (đúng giá trị nhưng thừa chữ, hoặc JSON hợp lệ nhưng thiếu field bắt buộc) và vẫn ra 0.

### `general/text_quality/`

| File | Metric | Map cột | Điểm kỳ vọng (R1 / R2 / R3) | Config khi chạy |
|---|---|---|---|---|
| `ragas_semantic_similarity.csv` | Semantic Similarity — cần cấu hình **embedding** | input, actual_output, expected_output | cao / thấp nhất / giữa | — |
| `ragas_instance_rubrics.json` | Instance Rubrics | input, actual_output, rubrics | **1.0 / 0.0 / 0.5** (mức 5 / 1 / 3) | — |
| `deepeval_summarization.csv` | Summarization (input = văn bản gốc, actual_output = bản tóm tắt) | input, actual_output | cao / thấp / giữa | — |
| `deepeval_hallucination.csv` | Hallucination — **THẤP = TỐT** | input, actual_output, context (hoặc retrieval_contexts) | ~0.0 / ~1.0 / ~0.5 | — |
| `deepeval_prompt_alignment.csv` | Prompt Alignment | input, actual_output | ~1.0 / ~0.0 / ~0.5 | Prompt instructions (2 dòng):<br>`Answer in English.`<br>`End the answer with the word DONE.` |
| `deepeval_geval.csv` | G-Eval | input, actual_output | cao / thấp / giữa | Rubric: `Check whether the answer gives the correct result for every arithmetic question in the input.` |

- Semantic Similarity dùng embedding nên hiếm khi về 0 kể cả câu không liên quan — so thứ tự, đừng so con số tuyệt đối.
- Instance Rubrics: cột `rubrics` là JSON có đúng 5 khoá `score1_description` … `score5_description`; mức judge chọn (1–5) lưu thành `(mức − 1) / 4`.
- Summarization lấy điểm thấp hơn giữa "bám nguồn" và "đủ ý": R3 bám nguồn nhưng thiếu 2/3 ý nên ra giữa.

### `general/conversational/` (JSON, map turns; Role Adherence map thêm chatbot_role)

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|
| `deepeval_conversation_completeness.json` | Conversation Completeness | ~1.0 / ~0.0 / ~0.5 |
| `deepeval_turn_relevancy.json` | Turn Relevancy | ~1.0 / ~0.0 / ~0.5 |
| `deepeval_role_adherence.json` | Role Adherence (role: math tutor) | ~1.0 / ~0.0 / ~0.5 |
| `deepeval_knowledge_retention.json` | Knowledge Retention | ~1.0 / ~0.0 / ~0.5 |

Mẫu chung: 2 lượt assistant — R1 cả 2 đạt, R2 cả 2 hỏng, R3 đạt 1 hỏng 1.

### `general/multimodal/` (JSON, map input + actual_output; cần judge **multimodal**)

| File | Metric | Điểm kỳ vọng (R1 / R2 / R3) |
|---|---|---|
| `deepeval_image_coherence.json` | Image Coherence | cao / thấp / giữa |
| `deepeval_image_helpfulness.json` | Image Helpfulness | cao / thấp / giữa |

Ảnh là URL công khai (GitHub raw, đã kiểm tra hoạt động, mỗi ảnh < 200 KB) — mở URL trong trình duyệt để tự xác nhận nội dung:

- Mèo: `.../n02123045_tabby.JPEG` — mặt mèo tabby cận cảnh
- Chuối: `.../n07753592_banana.JPEG` — buồng chuối trên cây
- Táo xanh: `.../n07742313_Granny_Smith.JPEG` — quả táo Granny Smith
- Chó: `.../n02099601_golden_retriever.JPEG` — chó golden retriever trên cỏ

(gốc: `https://raw.githubusercontent.com/EliSchwartz/imagenet-sample-images/master/`)

Máy chạy backend phải truy cập được `raw.githubusercontent.com` (backend tự tải ảnh khi chấm). Kịch bản: R1 chữ và ảnh khớp (nói mèo → ảnh mèo); R2 lệch hoàn toàn (nói mèo → ảnh chuối); R3 hai ảnh, 1 khớp 1 lệch.

---

## Cách chạy nhanh

1. Upload file vào workspace (CSV/JSON đều được app nhận).
2. Map cột theo bảng trên (tên cột trùng tên field nên app thường tự map). Cần map lại thì bấm **Map** ngay sau khi upload, hoặc **Map columns** ở dòng dataset đã lưu trên trang Datasets.
3. Tạo run **static mode**, chọn đúng metric của file, set config nếu bảng có ghi.
4. So điểm 3 records với cột "Điểm kỳ vọng". Cột `note` trong từng record nhắc lại kỳ vọng của record đó.
