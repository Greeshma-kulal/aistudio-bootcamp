from pathlib import Path
import shutil

base = Path(__file__).resolve().parent
previous = base.parent / "day-10-grounded-rag"

code = (previous / "rag.py").read_text(encoding="utf-8")


def replace(old, new):
    global code

    if old not in code:
        raise ValueError(f"Expected code not found: {old}")

    code = code.replace(old, new, 1)


replace(
    'load_dotenv(BASE_DIR / ".env")',
    '''load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / "day-10-grounded-rag" / ".env")'''
)

replace(
    "self.engine = None",
    '''self.engine = None
        self.last_sources = []
        self.last_usage = {}
        self.fix = "baseline"'''
)

replace(
    "safe_question = mask_pii(question)",
    '''self.last_sources = []
        self.last_usage = {}
        safe_question = mask_pii(question)'''
)

replace(
    "k=5",
    'k=2 if self.fix == "Context precision" else 5'
)

replace(
    "if not sources:",
    '''self.last_sources = sources

        if not sources:'''
)

replace(
    '"content": SYSTEM_PROMPT',
    '''"content": SYSTEM_PROMPT + (
                            "\\\\nSelect the complete answer sentence, not an incomplete fragment. Choose the source that directly addresses the question."
                            if self.fix == "Answer relevancy"
                            else ""
                        )'''
)

replace(
    'raw = response.choices[0].message.content or ""',
    '''raw = response.choices[0].message.content or ""

            if response.usage:
                self.last_usage = {
                    "input_tokens": response.usage.prompt_tokens,
                    "output_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }'''
)

replace(
    "and quote in source[\"text\"]",
    '''and quote in source["text"]
                and (
                    self.fix != "Faithfulness"
                    or quote == source["text"].partition("?")[2].strip()
                )'''
)

(base / "rag_observed.py").write_text(
    code,
    encoding="utf-8"
)

shutil.copy(
    previous / "guardrails.py",
    base / "guardrails.py"
)

print("Observable RAG pipeline created successfully")