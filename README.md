# Offline RAG + Power BI (Zero Cloud, Human-Approved Updates)

![Offline RAG and VS Code Human Approval Gate](docs/hero_rag_hitl_split.png)

A working proof-of-concept pairing **local RAG** (retrieval-augmented generation, meaning the AI searches your own files first and cites them instead of guessing from memory) with **Power BI Desktop**, running 100% offline on one PC with zero data sent to ChatGPT, Claude, or any cloud service.

**Demo video (4:30):** [Watch the full live run on LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7542659248112078849/)

> Internet access is physically disabled at `00:20` via `ncpa.cpl` before any prompts are sent. The disconnected network icon stays visible in the taskbar through the rest of the demo.

---

## Why This Exists

Most businesses hesitate to paste customer logs, financial records, or internal policies into cloud AI tools. Even when they do, AI models often guess missing numbers or write silent mistakes directly into reports.

This setup fixes all three issues:
- **Zero cloud exposure:** Every document search and model response runs locally on one PC (RTX 3060 GPU).
- **Grounded answers with citations:** Pulls answers from uploaded store logs and policy documents and lists the exact source files.
- **Human sign-off before anything changes Power BI:** The AI never edits the report directly. A local approval prompt pauses every generated formula for manual review before touching the model file.

---

## Proof From the Live Demo

### 1. Grounded Answers + Refusing to Guess (`01:17` – `03:00`)

![AnythingLLM Citations and Hallucination Refusal](docs/rag_citations_refusal.png)

- **Week 7 Delivery Spike (`Delivery Speed`):** On the chart alone, SwiftPost spiking past 5 days while MetroExpress hit 3 days looked like a courier issue. Querying messy internal logs separated both causes with exact file citations:
  - *Store-side failures (`ops_warehouse_notes.txt`):* Thermal label printers failed after a voltage surge and 2 packers called in sick, slowing down both couriers.
  - *SwiftPost-only delays (`weekly_sync_standup_notes.txt`, `courier_dispatch_emails_oct.txt`):* A transporter strike and a broken pickup van explain why SwiftPost spiked much higher.
- **Hallucination Check:** Asking for two rules that don't exist anywhere in the uploaded documents (sibling discount percentage and maximum cap on late fees) returned: `"Not found in provided company records."`

### 2. Updating Power BI Safely Through Approval (`03:08` – `04:20`)

- School tuition dashboard: **120 students**, **$63,300 billed**, **$45,150 collected**, **85 paid vouchers**, and **35 overdue** (15 with installment plan waivers, 20 without).
- The fee policy adds a **5% late fee on overdue tuition after 15 days**, which was missing from Power BI.
- The local model drafted the `Overdue Fees With Penalty` DAX measure from the policy doc. Copying it triggered the VS Code approval prompt (`Inject into fee_vouchers.tmdl? [y/N]:`), shown in the hero screenshot above. Pressing `y` wrote the formula into the report's **TMDL** file (a plain-text file Power BI Projects use to store tables and formulas so tools and Git can track changes).
- Reopening `OfflineDemo.pbip` loaded the new measure and populated the card with **$10,658**.

<details>
<summary>View final Power BI output ($10,658 card)</summary>

![Final Power BI Result](docs/powerbi_final_output.png)

</details>

---

## Stack

- **LM Studio (`127.0.0.1:1234`):** Serves Google's open-weight `google/gemma-4-12b-qat` locally on an RTX 3060 GPU
- **AnythingLLM:** Local RAG workspace that indexes uploaded logs/policies and attaches citations
- **Power BI Desktop (`.pbip` / TMDL):** Reporting, data model, and KPI visuals
- **VS Code + local clipboard check (`dax_watcher.py`):** Blocks AI output until manually approved (`[y/N]`)
- **Git:** Version control so any model edit can be rolled back cleanly

All records in this demo are synthetic (`STU-24-...` IDs, fictional store logs and school fee policies). No real client or personal data is included.

---

## Author

**Usama Ali** | Data Analyst & BI Automation  
Portfolio: [tsylanaatadbwen.github.io/UsamaAli.github.io](https://tsylanaatadbwen.github.io/UsamaAli.github.io/)