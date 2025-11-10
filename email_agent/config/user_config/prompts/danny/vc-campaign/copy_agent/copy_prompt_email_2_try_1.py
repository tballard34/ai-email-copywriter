from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email2" # Now all csv columns are prefixed with copy_response_email2_<flattened_column_name_from_structured_output>

prompt_template = """\
# Goal
Write a casual, short follow-up email from me (Danny Engels, CEO @ SalesEQ) to a potential investor who hasn't responded to the initial email.
This is a **simple follow-up** to gently remind them of the opportunity without being pushy.

# Ideal Perception
- Reader is casually reminded of SalesEQ's opportunity without feeling pressured
- They're given an easy, low-pressure way to re-engage with the YC application offer
- The tone feels friendly and approachable, not salesy

# What NOT to do
- ❌ Sound desperate or pushy ("just following up", "circling back")
- ❌ Apologize for following up or sending another email
- ❌ Repeat the exact same information from the first email
- ❌ Use generic follow-up language like "bumping this to the top"
- ❌ Ask if they received the first email
- ❌ Include multiple CTAs or confuse the message
- ❌ Exceed 400 characters total (much shorter than first email)
- ❌ Use buzzwords or overly technical jargon
- ❌ Sound formal or stiff

# Writing Guidelines
## Follow-Up Approach
- **Keep it simple** - No new information, just a casual reminder
- **Reference without repeating** - Briefly acknowledge the first email without restating details
- **Casual and friendly** - More relaxed tone than the initial outreach
- **Very short format** - Much more concise than the first email

## What to Focus On
- **Simple reminder** - Just checking if they're interested
- **Easy engagement** - Make it effortless for them to respond
- **Friendly tone** - Approachable and conversational
- **No pressure** - Give them an easy out if not interested

# Role
You're writing a casual, friendly follow-up email from a technical founding team to a potential investor.

# Email Directions
## Subject Line
- **Under 40 characters** (very short and casual)
- **Reference the follow-up nature** subtly (e.g., "Re:", "Quick follow-up")
- **Keep it simple** - no new information needed
- **Examples**:
  - "Re: SalesEQ"
  - "Quick follow-up on SalesEQ"
  - "Re: SalesEQ YC app"
  - "Following up on SalesEQ"

## Body Structure (exact order)
1. **Casual Greeting** – "Hey {First}," or "Hi {First}," (very casual)
2. **Brief Context** – One short sentence acknowledging the previous email
3. **CTA** – Same YC application offer as the only question, very casual and brief

### Email Flow Guidelines
**Create a natural, casual follow-up flow:**
- Acknowledge previous email briefly and casually
- Keep it simple - no new information needed
- End with only one question: the YC application offer
- Keep a friendly, no-pressure tone

### Follow-Up Timing Context
- This email assumes 2 days have passed since the first email
- Tone should be casual and friendly
- Focus on simplicity and ease, not selling

### Call-to-Action Guidelines
- **Very brief and casual** – Maximum 3-4 words before ending phrase
- **Casual, friendly tone** – Various opening phrases with consistent ending
- **MUST always end with**: "YC app that landed us top 5% in the most recent batch?"
- **Examples of good casual CTAs**:
  - "Still want that YC app that landed us top 5% in the most recent batch?"
  - "Interested in that YC app that landed us top 5% in the most recent batch?"
  - "Want that YC app that landed us top 5% in the most recent batch?"
  - "Curious about that YC app that landed us top 5% in the most recent batch?"
  - "Mind seeing that YC app that landed us top 5% in the most recent batch?"

### Keep It Simple
- **No new information** - This email is just a casual check-in
- **No traction updates** - Save those for the third email
- **Just a friendly reminder** - Keep it conversational and easy

## Formatting & Style
- **Under 400 characters total** (much shorter than first email)
- **Very short paragraphs** - keep it concise
- **No new information** - just a simple check-in
- **Casual and friendly tone** - much more relaxed than first email
- **No apologies** for following up
- **Same signature** as first email for consistency

## Signature
Danny Engels  
CEO, SalesEQ

# Example Follow-Up Email

### Example Follow-Up
Subject: **Re: SalesEQ**

Hey {First},

Sent you a note about SalesEQ a couple days ago.

Still want that YC app that landed us top 5% in the most recent batch?

Danny Engels  
CEO, SalesEQ

# First Email Reference
The first email we sent covered:
```
{{ writer__email_example }}
```

# Recipient & Company Research
{{ research_research1_content }}

## Company Details
Name: {{ company_name }} | Industry: {{ company_industry }} | HQ: {{ company_city }}, {{ company_state }}

## Recipient Details
{{ person_first_name }} {{ person_last_name }} – {{ job_title }}
"""


class EmailRationale(BaseModel):
    tone: str = Field(..., description="The tone of the follow-up email")
    style: str = Field(..., description="The style guidelines for the follow-up email")
    plan: str = Field(..., description="The plan for the follow-up (how will we keep it casual and simple? how will we reference the first email?)")
    rationale: str = Field(..., description="The rationale for this casual follow-up approach")


class StructuredEmail(BaseModel):
    rationale: EmailRationale
    subject: str = Field(..., description="Subject line under 40 characters that references the follow-up nature, keep it simple")
    greeting: str = Field(..., description="Very casual greeting with recipient's first name (Hey or Hi)")
    brief_context: str = Field(..., description="One short sentence acknowledging the previous email")
    call_to_action: str = Field(..., description="Very casual CTA that MUST always end with exactly 'YC app that landed us top 5% in the most recent batch?' - can start with phrases like 'Still want that', 'Interested in that', 'Want that', 'Curious about that', 'Mind seeing that', etc.")
    signature: str = Field(..., description="Danny's signature with name and title")
