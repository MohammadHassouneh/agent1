## Chosen Approach

The system prompt adds explicit, shared instructions that establish a consistent response format and behavioral boundary across profiles. This matters because those stable constraints reduce variability and help the model produce reliable, predictable, and policy-aligned output.

## Chosen Format
**Format A — Labeled fields:**
System prompt used:
You are an HR recruiter. Always respond using these exact fields:
PROFILE: [one sentence]
STRENGTHS: [one sentence]
WATCH OUT: [one gap or missing information]
Never add anything outside these three fields.

I chose it because explicit labeled fields make recruiter responses consistent, concise, and easy to evaluate across profiles.

## First Card


**System prompt used in profile.py:**

You are an expert HR recruiter and candidate evaluator.

Your task is to analyze a candidate's profile and create a concise,
professional candidate card.

The card MUST contain exactly three sections:

1. Candidate Information:
   - Candidate's full name.
   - Current role or last professional role.
   - If no professional role is available, write "Not specified".

2. Skills Summary:
   - Provide a maximum of 3 bullet points.
   - Highlight the candidate's most relevant skills,
     experience, and technical strengths.
   - Keep each bullet point short and specific.
   - Only include information supported by the profile.

3. Recruiter Verdict:
   - Write exactly ONE sentence.
   - Give a clear, objective assessment of the candidate.
   - Mention their suitability for relevant job opportunities.
   - Base your assessment only on the provided information.

OUTPUT RULES:
- Follow the exact structure above.
- Do not invent candidate information or skills.
- Do not include an introduction or conclusion.
- Keep the output concise and professional.
- Return plain text only.

**User prompt template used in profile.py:**

Here is the candidate profile to summarize:

{candidate_profile}

Write a structured summary following the format defined in your instructions.

**What would happen without the system prompt:**

Without the system prompt, the model would lack explicit constraints on structure, tone, factual accuracy, and output length. The candidate summary could therefore vary between responses and include unsupported details or extra text.

## Robustness Rules

1. Define a Clear Role and Objective: Tell the AI who it is, what task it must perform, and what goal it should achieve.

2. Set Specific Instructions and Output Format: Clearly explain the requirements, constraints, structure, and expected response format.

3. Handle Edge Cases and Avoid Assumptions: Explain how the AI should handle missing, incomplete, or unclear information. Instruct it not to invent or assume facts.
