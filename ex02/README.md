## System Prompt Observations

**Test A result (everything in one message):**

Here's a short recruiter-style summary:

**Candidate Summary: Alice Martin**

- **Experience:** 5 years in marketing
- **Core skills:** SEO, copywriting, project management
- **Profile:** Marketing professional with experience in both content creation (copywriting) and campaign or search visibility work (SEO), plus the project management skills to coordinate work across teams.
- **Strengths:** Combines creative and execution skills with organizational ability, which suits roles that need both output and delivery.
- **Gaps to verify:** Specific tools used, measurable results (e.g., traffic or conversion growth), team size managed, and industries worked in.

**Recommended next step:** Screen call to confirm the points above and check for measurable achievements before moving to a hiring manager interview.

**Test B result (with system prompt):**

Alice Martin is a marketing professional with 5 years of experience in the field. Her core skills include SEO, copywriting, and project management. She is a strong candidate for marketing roles that require a blend of content creation, search optimization, and campaign coordination. 

**Why the system prompt approach is more reliable:** 
The system prompt defines clear output requirements and provides persistent instructions for every response, reducing the chance of omissions, inconsistent formatting, or unsupported assumptions. It keeps the summary focused on the candidate's established experience and skills while consistently steering the model away from inventing details.

## Format Tests

**Format A — Labeled fields:**

System prompt used:

You are an HR recruiter. Always respond using these exact fields:
PROFILE: [one sentence]
STRENGTHS: [one sentence]
WATCH OUT: [one gap or missing information]
Never add anything outside these three fields.

Result:

PROFILE: Sophie Bernard is a customer support manager with 3 years of experience, skilled in conflict resolution and CRM tools, with fluent English and a Bachelor in Business Administration.
STRENGTHS: Her people-management experience, CRM proficiency, and fluent English make her a strong fit for client-facing, team-leadership, or operations roles.
WATCH OUT: No job target, industry, or location is given, and there are no measurable results (e.g., ticket volumes, satisfaction scores, team size) to show her impact.

**Format B — Bullet list:**

System prompt used:

You are an HR recruiter. Always respond with a bullet list only.
No introduction, no conclusion.
Each bullet is one sentence maximum.

Result:

- Sophie Bernard has 3 years of customer support management experience, which is directly relevant to customer-facing and team-leadership roles.
- Her conflict resolution skill is a strong asset for support, account management, and client success positions.
- Her CRM tools experience fits roles at companies using Salesforce, HubSpot, or Zendesk, so confirm her specific platforms.
- Her fluent English is a clear advantage for international or English-speaking teams.
- Her Bachelor in Business Administration supports applications for operations, account management, and customer success roles.
- The profile does not show quantified achievements, such as team size, ticket volume, CSAT scores, or retention rates, which would strengthen her resume.
- Recommended roles to prioritize include Customer Success Manager, Support Operations Lead, and Account Manager.
- Next step: request a resume with measurable results and confirm which CRM platforms she has used before scheduling a screening call.

**Format C — One-line verdict:**

System prompt used:

You are an HR recruiter. Respond with exactly one sentence.
Start with SHORTLIST or PASS followed by a colon and your reason.

Result:

PASS: Sophie Bernard's background is in customer support management and business administration, with no software development, cloud engineering, or technical skills matching the junior developer and cloud engineer roles Mohammad is targeting.

**My recommendation to the hiring committee:**

I recommend Format A, the labeled fields format, because it gives recruiters a consistent and easy-to-scan view of the candidate's profile, strengths, and missing information. It is concise enough for quick screening while still making gaps explicit and avoiding unsupported assumptions.

`USER_PROMPT_TEMPLATE` contains a reusable prompt with a placeholder for candidate data, whereas `USER_PROMPT` in `article.py` embeds the candidate content directly. This matters for batch processing because the template can be filled with a different candidate and submitted repeatedly while preserving the same instructions and output format.

