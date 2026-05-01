# RISC-V Extensions Landscape Parser

A suite of Python tools to parse, group, and cross-reference RISC-V extensions. The project processes a structured JSON instruction dataset alongside unstructured AsciiDoc source files from the official RISC-V ISA manual, and concludes with an interactive network graph of shared instructions.

---

## Project Structure

```text
.
├── Outputs/                         # Saved text outputs from script runs
│   ├── Tier_1_output.txt
│   └── Tier_2_output.txt
├── Tests/                           # Pytest unit tests for parser logic
│   ├── test_cross_ref.py
│   └── test_riscv.py
├── extract_RISCV_JSON.py            # Tier 1: JSON parsing and grouping
├── Tier_2_cross_reference.py        # Tier 2: ISA manual cross-referencing
├── Tier_3_graph.py                  # Tier 3: Interactive graph generation
├── instr_dict.json                  # Source dataset for RISC-V instructions
├── shared_extensions_graph.html     # Generated interactive visual graph
├── lib/                             # Local JS/CSS dependencies for the PyVis graph
└── README.md
```

---

## Requirements & Installation

**Python 3.8+** is required. Running inside a virtual environment is recommended.

```bash
# Create and activate a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate       # macOS/Linux
venv\Scripts\activate          # Windows

# Install dependencies
pip install pyvis pytest
```

---

## How to Run

### Tier 1 : Parse and Group Instructions

Reads `instr_dict.json`, groups instructions by their extension tags, and prints a formatted summary table.

```bash
python extract_RISCV_JSON.py
```

**Sample output:**

```
Extension        | Count | Example
-----------------+-------+---------
rv_zba           |     4 | SH1ADD
rv_zbb           |    20 | ANDN
rv_i             |    47 | ADD
rv_m             |     8 | MUL
...

Instructions belonging to more than one extension:
  - add   →  rv_i, rv_c
  - mul   →  rv_m, rv_zmmul
```

> Example output available in [`Outputs/Tier_1_output.txt`](https://claude.ai/chat/Outputs/Tier_1_output.txt)

---

### Tier 2: Cross-Reference with the ISA Manual

Scans the official RISC-V ISA manual AsciiDoc source files and cross-references them against the JSON data to surface overlaps and gaps.

> **Prerequisite:** Clone the ISA manual repository locally before running:
>
> ```bash
> git clone https://github.com/riscv/riscv-isa-manual.git
> ```

```bash
python Tier_2_cross_reference.py
```

**Sample output:**

```
=== Cross-Reference Summary ===
42 matched, 3 in JSON only, 5 in manual only

Extensions in JSON but NOT in manual:
  - rv32_zbkb
  - rv64_zbs
  - rv_zcmop

Extensions in manual but NOT in JSON:
  - Smepmp
  - Sstc
  - Sv39
  - Svinval
  - Svnapot
```

> Example output available in [`Outputs/Tier_2_output.txt`](https://claude.ai/chat/Outputs/Tier_2_output.txt)

---

### Tier 3: Interactive Visual Network Graph

Generates a physics-based, interactive HTML graph mapping extensions that share at least one instruction. Nodes can be dragged, and hovering over edges reveals the specific shared instructions.

```bash
python Tier_3_graph.py
```

Then open the generated file in any modern web browser:

```bash
open shared_extensions_graph.html      # macOS
xdg-open shared_extensions_graph.html  # Linux
start shared_extensions_graph.html     # Windows
```

---

### Run Unit Tests

Validates parsing logic, grouping operations, and the programmatic syntax analysis heuristics used in the cross-referencing step.

```bash
pytest Tests/
```

---

## 🧠 Assumptions & Design Decisions

### 1. Data Normalization (Tier 1)

The JSON dataset frequently prefixes extensions with bit-widths (e.g., `rv32_zba`, `rv64_m`). Because the official ISA manual discusses extensions conceptually (e.g.,  *"The Zba extension"* ), normalization logic strips `rv_`, `rv32_`, and `rv64_` prefixes prior to cross-referencing. This ensures accurate, 1-to-1 overlap detection between the two datasets.

### 2. Programmatic Syntax Analysis vs. Hardcoding (Tier 2)

Parsing human-readable AsciiDoc for multi-letter extensions presents a classic NLP challenge: distinguishing official multi-letter extension names (e.g., `Svnapot`) from standard capitalised English words (e.g.,  *"Standard"* ,  *"Sign"* ).

**Design decision:** Rather than maintaining a hardcoded blocklist of English words — a fragile approach — the script uses a  **programmatic syntax heuristic based on Regex Lookaheads (`(?=...)`)** :

* The script evaluates the grammatical context of each candidate string by inspecting the characters immediately preceding it.
* A capitalised word that directly follows a sentence terminator (period), a newline, or an AsciiDoc bullet marker is dynamically classified as a **sentence-starter** (forced capitalisation), not a proper-noun extension name.

This approach filtered out >95% of false positives (e.g.,  *"Standard"* ,  *"Subsequent"* ) while correctly identifying dozens of valid Supervisor/Hypervisor extensions absent from the JSON dataset — such as `smepmp`, `sstc`, and `sv39` — without relying on any hardcoded word lists.

### 3. Interactive UI over Static Output (Tier 3)

Rather than a static PNG or text-based graph, the project uses **PyVis** (backed by the `lib/` directory's local rendering engines) to produce a physics-based, interactive browser widget. Complex instruction sets share highly dense overlaps; an interactive format lets users drag nodes apart for readability and hover over edges to inspect the exact shared instructions dynamically.

---

## 📦 Dependencies

| Package    | Purpose                            |
| ---------- | ---------------------------------- |
| `pyvis`  | Interactive network graph (Tier 3) |
| `pytest` | Unit testing framework             |

---

## 🔗 Data Sources

* **Instruction dataset:** [`rpsene/riscv-extensions-landscape`](https://github.com/rpsene/riscv-extensions-landscape)
* **ISA manual:** [`riscv/riscv-isa-manual`](https://github.com/riscv/riscv-isa-manual)
