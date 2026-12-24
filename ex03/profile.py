"""
profile.py
----------
Exercise 03 — Three Profiles, One Format

Reads candidate profiles from candidates.txt, generates labeled and prose
summaries for each profile using Groq, and writes all cards to index.html.

Usage:
    python3 profile.py
"""

import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request


# ============================================================
# Configuration
# ============================================================

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE = 0.3
MAX_TOKENS = 700
MAX_RETRIES = 3

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE = os.path.join(SCRIPT_DIR, "index.html")
CANDIDATES_FILE = os.path.join(SCRIPT_DIR, "candidates.txt")

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HR Dashboard</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Candidate Review</p>
            <h1 class="publication-name">HR Dashboard</h1>
            <p class="publication-tagline">Structured. Consistent. Reliable.</p>
        </div>
    </header>

    <main class="container">
        <h2 class="section-title">Labeled Format</h2>
        <div class="cards-grid">
            <!-- LABELED_CARDS -->
        </div>

        <h2 class="section-title">Plain Prose Format</h2>
        <div class="cards-grid">
            <!-- PROSE_CARDS -->
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 1x0 &mdash; Follow the Rules &mdash; Discovery Piscine AI</p>
    </footer>
</body>
</html>
"""


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    """Load key=value pairs from .env into the environment."""
    parent_dir = os.path.dirname(SCRIPT_DIR)
    possible_files = [
        os.path.join(SCRIPT_DIR, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    env_file = next((path for path in possible_files if os.path.isfile(path)), None)

    if env_file is None:
        print("\n[ERROR] .env file not found.")
        print("Create .env beside profile.py or in its parent folder.")
        print("Add: GROQ_API_KEY=your_actual_key\n")
        sys.exit(1)

    with open(env_file, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" not in line:
                print(f"[WARNING] Invalid .env line {line_number}; skipping.")
                continue

            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip().strip('"').strip("'")


def get_api_key() -> str:
    """Return the configured Groq API key."""
    key = os.environ.get("GROQ_API_KEY", "").strip()

    if not key or key == "your_key_here":
        print("\n[ERROR] GROQ_API_KEY is missing or still a placeholder.")
        print("Add your real key to the .env file.")
        print("Get a key at https://console.groq.com\n")
        sys.exit(1)

    return key


# ============================================================
# Prompts — edit this section if the exercise requires it
# ============================================================

USER_PROMPT_TEMPLATE = """
Here is the candidate profile to summarize:

{candidate_profile}

Write a summary following the format defined in your system instructions.
"""

SYSTEM_PROMPT_LABELED = """
You are an expert HR recruiter and candidate evaluator.

Create a concise, professional candidate card containing exactly these
three sections:

1. Candidate Information:
   - Candidate's full name.
   - Current role or last professional role.
   - If unavailable, write "Not specified".

2. Skills Summary:
   - A maximum of 3 bullet points.
   - Include the most relevant skills, experience, and strengths.
   - Only use information supported by the profile.

3. Recruiter Verdict:
   - Exactly ONE complete sentence.
   - Give an objective assessment of suitability for relevant roles.
   - Base the assessment only on the supplied profile.

Output rules:
- Use the three section headings above.
- Do not add an introduction or conclusion.
- Never invent facts, skills, qualifications, or experience.
- If the profile is incomplete, still produce all three sections.
- For an entirely unknown profile, state that the name, role, and skills
  are not specified, and explain that there is insufficient information
  to assess suitability.
- Return plain text only.
- Keep the complete response concise (under 100 words).
"""

SYSTEM_PROMPT_PROSE = """
You are an expert HR recruiter and candidate evaluator.

Write a concise, professional candidate summary in plain prose. Communicate
the same information required by the labeled version:

- The candidate's full name.
- Their current or last professional role.
- Up to 3 relevant skills, experiences, or technical strengths.
- A one-sentence, objective assessment of their suitability for relevant
  job opportunities.

Output rules:
- Use complete, natural sentences in one short paragraph.
- Do not use headings, labels, field names, bullet points, or numbered lists.
- Never invent facts, skills, qualifications, or experience.
- If the name or role is unavailable, say it is not specified.
- If the profile is entirely unknown, state that there is insufficient
  information to identify or assess the candidate.
- Always provide a complete, non-empty response.
- Return plain text only.
- Keep the complete response concise (under 100 words).
"""


# ============================================================
# Groq API call
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """Call Groq, retry empty responses, and report incomplete responses."""
    api_key = get_api_key()

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }

    request_data = json.dumps(payload).encode("utf-8")
    last_error = "No response received."

    for attempt in range(1, MAX_RETRIES + 1):
        request = urllib.request.Request(
            GROQ_URL,
            data=request_data,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "python-urllib/3",
            },
            method="POST",
        )

        print(f"    API attempt {attempt}/{MAX_RETRIES}...")

        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                data = json.loads(response.read().decode("utf-8"))

            choices = data.get("choices") or []
            if not choices:
                last_error = "The API returned no choices."
                content = ""
                finish_reason = None
            else:
                choice = choices[0]
                message = choice.get("message") or {}
                content = (message.get("content") or "").strip()
                finish_reason = choice.get("finish_reason")
                last_error = "The API returned an empty message."

            print(f"    Finish reason: {finish_reason}")
            print(f"    Response length: {len(content)} characters")

            if content:
                if finish_reason == "length":
                    print("    [WARNING] Response was truncated by the token limit.")
                    return content + "\n[WARNING: Response may be incomplete.]"

                return content

            print(f"    [WARNING] {last_error}")

        except urllib.error.HTTPError as error:
            body = error.read().decode("utf-8", errors="replace")
            print(f"    [ERROR] Groq HTTP {error.code}: {body[:500]}")

            if error.code in (400, 401, 403):
                return f"[GENERATION FAILED: Groq returned HTTP {error.code}. Check the API request and key.]"

            last_error = f"Groq returned HTTP {error.code}."

            if error.code == 429 and attempt < MAX_RETRIES:
                wait_seconds = 5 * attempt
                print(f"    Waiting {wait_seconds} seconds before retrying...")
                time.sleep(wait_seconds)

        except (urllib.error.URLError, TimeoutError, OSError) as error:
            last_error = f"Connection error: {error}"
            print(f"    [ERROR] {last_error}")

        except (json.JSONDecodeError, KeyError, TypeError) as error:
            last_error = f"Could not parse the API response: {error}"
            print(f"    [ERROR] {last_error}")

        if attempt < MAX_RETRIES:
            time.sleep(2)

    return f"[GENERATION FAILED] {last_error} Please run the script again."


# ============================================================
# Read candidate profiles
# ============================================================

def load_candidates(filepath: str = CANDIDATES_FILE) -> list:
    """Read candidate profiles separated by --- on its own line."""
    if not os.path.isfile(filepath):
        print(f"\n[ERROR] Candidate file not found: {filepath}")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as file:
        content = file.read()

    raw_chunks = re.split(r"^---\s*$", content, flags=re.MULTILINE)
    profiles = []

    for chunk in raw_chunks:
        clean_lines = [
            line for line in chunk.splitlines()
            if not line.strip().startswith("#")
        ]
        clean_profile = "\n".join(clean_lines).strip()

        if clean_profile:
            profiles.append(clean_profile)

    if not profiles:
        print(f"\n[ERROR] No candidate profiles found in {filepath}")
        sys.exit(1)

    return profiles


# ============================================================
# Generate HTML cards
# ============================================================

def format_cards(cards: list, label_offset: int = 1) -> str:
    """Convert generated summaries into HTML card elements."""
    html_cards = []

    for number, card_content in enumerate(cards, start=label_offset):
        card_content = (card_content or "").strip()

        if not card_content:
            card_content = (
                "Summary unavailable. Please run the script again."
            )

        paragraphs = []
        for line in card_content.splitlines():
            line = line.strip()
            if line:
                paragraphs.append(f"            <p>{html.escape(line)}</p>")

        if not paragraphs:
            paragraphs.append(
                "            <p>Summary unavailable. Please try again.</p>"
            )

        formatted_content = "\n".join(paragraphs)

        html_cards.append(
            '        <div class="card">\n'
            f'            <div class="card-number">Candidate {number}</div>\n'
            f'{formatted_content}\n'
            '        </div>'
        )

    return "\n\n".join(html_cards)


def generate_html(
    labeled_cards: list,
    prose_cards: list,
    html_file: str = HTML_OUTPUT_FILE,
) -> None:
    """Write both sets of candidate cards into index.html."""
    html_document = HTML_TEMPLATE

    html_document = html_document.replace(
        "<!-- LABELED_CARDS -->",
        format_cards(labeled_cards),
    )
    html_document = html_document.replace(
        "<!-- PROSE_CARDS -->",
        format_cards(prose_cards),
    )

    with open(html_file, "w", encoding="utf-8") as file:
        file.write(html_document)

    print(
        f"\nGenerated {len(labeled_cards)} labeled and "
        f"{len(prose_cards)} prose cards."
    )
    print(f"HTML file written to: {html_file}")


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    load_env()

    candidates = load_candidates()
    print(f"\nFound {len(candidates)} candidate profile(s).")
    print(
        f"Generating both formats "
        f"({len(candidates) * 2} API calls in total)..."
    )

    labeled_cards = []
    for index, profile in enumerate(candidates, start=1):
        print(f"\n[Labeled] Candidate {index}/{len(candidates)}")
        prompt = USER_PROMPT_TEMPLATE.format(candidate_profile=profile)
        labeled_cards.append(call_ai(SYSTEM_PROMPT_LABELED, prompt))

    prose_cards = []
    for index, profile in enumerate(candidates, start=1):
        print(f"\n[Prose] Candidate {index}/{len(candidates)}")
        prompt = USER_PROMPT_TEMPLATE.format(candidate_profile=profile)
        prose_cards.append(call_ai(SYSTEM_PROMPT_PROSE, prompt))

    generate_html(labeled_cards, prose_cards)
