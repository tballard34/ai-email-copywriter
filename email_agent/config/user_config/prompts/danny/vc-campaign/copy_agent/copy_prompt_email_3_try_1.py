from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email3" # Now all csv columns are prefixed with copy_response_email3_<flattened_column_name_from_structured_output>

prompt_template = """# Goal
Write me an email to the email recipient at their company. This email is from me (Danny Engels) at SalesEQ. The email is meant to generate interests from investors. The call to action should be about showing the investor how the product works.

This is a follow-up email - I reached out a few days ago but haven't heard back. I want to share updated traction metrics to show our momentum since the first email.

# Ideal Perception
- We want the email recipient to be interested in the product and want to learn more
- The call to action should be offering to explain more about the product
- All value props should be focused on agents, advanced analytics, or agents updating CRM to ensure accurate sales data
- All value props should be tied directly back to business value
- They should see we've made progress since the first email

# What not to do
- Do NOT use a call to action that asks for a meeting
- This email is NOT a sales pitch, we want to generate investor interest with the eventual goal of meeting with someone to see if they'd like to investment
- Do NOT try to sell any of the recipients on SalesEQ we want to get a meeting with potential investors
- Do NOT sound overally eager in call to action, use variations of the example call to actions
- Do NOT have a lengthy a call to action
- Do NOT make the call to action seem overly salesly

# Role
You are talking to the email recipient at their company casually over email. You are trying to resonate with them and help them by offering them a great investment opportunity.

# Email Directions
## Email Structure
- Subject line
- Greeting
- Reference to first email + updated traction
- How we are creating value/Value Prop (same as first email)
- Call to Action (same style as first email)
- Signature

## Emailing Tips and Tricks
The perfect email should:
- Be less than 90 words
- Use 1 to 2 sentence paragraphs so it can be scanned
- Never include ANY links or attachments (aka contain only text)
- Write like you talk
- Imagine the reader is a 6th grader - use simple language
- AVOID email clichés
- Only ask 1 question maximum

## Email Subject line
### Email Subject line examples
- [Recipient] + SalesEQ update
- quick update: saleseq traction
- [name], saleseq progress since last week
- [custom subject line tailored to the recipient showing progress]

### The best subject lines:
- NUMBER ONE THING: Get the person to open the email
- Highlighting progress/momentum
- Are short and concise (less than 4 words TOTAL)
- Show updated metrics
- Are Personalized to the recipient and their company
- Avoid clickbait

### Subject Line Directions
- Pick one of the subject line examples above (randomly and with common sense) and tinker with it
- Personalize the subject you choose to the recipient and their company
- Use the research report to help you personalize the subject line
- The subject line should reference progress/updates

## Email Greeting
hey [insert recipient first name],

## Email Reference to First Email + Updated Traction
### Reference Options
- "reached out last week about SalesEQ - quick update on traction:"
- "sent you a note a few days ago about our sales coaching agent - some progress since then:"
- "following up on my email from last week - wanted to share updated metrics:"

### Updated Traction Metrics (show growth from first email)
Use these updated metrics to show progress:
- **59 Weekly Active Users** (up from 53 WAU mentioned in first email)
- **22,000+ personalized email campaign** (up from 20,000+)
- **3.2% response rate** (up from 3%)
- **33% of responses book demos** (up from 30%)
- **Top 5% YC application** (same as mentioned in first email)

### Example Updated Traction Reference
"reached out last week about SalesEQ - quick update: we're now at 59 WAU (up from 53) and our email campaign hit 3.2% response rate."

## Email Value Prop (Use same style as first email)
### Cool Features of SalesEQ
### SalesEQ: Agentic Sales Management & Coaching

| Feature | What It Does | Why VCs Care (Business Impact) |
|---------|--------------|--------------------------------|
| **Agent-Assist Coaching Loop** | AI listens in real time, flags coachable moments, and enables reps to improve with using expensive enablement resources that are almost always time constrained. | Compresses rep ramp time and lifts win-rate without adding headcount. |
| **Smart Question Analytics** | Auto-classifies every question (open/closed; Discovery · How · Impact) and surfaces patterns by rep & team. | Introduces a new KPI that correlates with deal velocity and creates a measurable coaching lever. |
| **Hands-Free CRM Hygiene** | Summarizes call, extracts next steps, and syncs to the right deal/contact in seconds. | Delivers **100 % data completeness**, freeing reps from admin tasks and giving leadership a single source of truth. |
| **Dynamic BANT / MEDDICC Scoring** | ML scores qualification signals live and alerts managers to at-risk deals. | Provides an objective pipeline health signal for proactive intervention and tighter forecasts. |
| **EQ & Engagement Index** | Quantifies confidence, energy, rapport; benchmarks against top performers. | Adds a behavioral layer to performance analytics, prioritizing high-impact coaching. |
| **Collaborative Call Library** | One-click share links + annotated highlights; peers/managers leave timestamped feedback. | Institutionalizes best practices, shortens feedback loops, and preserves tribal knowledge at scale. |

---

### Why Pristine, Granular CRM Data Is a Game-Changer

1. **Forecast Accuracy Jumps:** When every call auto-logs next steps, budget, and decision maker info, pipeline hygiene improves and revenue predictions swing from ±25 % guesswork to single-digit variance.
2. **Targeted Coaching:** Clean labels on question quality, objection handling, and stage progression let managers coach precisely where reps struggle—cutting generic ride-alongs and boosting win-rates faster.
3. **Upsell & Cross-Sell Insights:** Rich transcripts tagged to accounts expose new pain points and expansion signals the moment they surface, unlocking incremental ARR that traditional CRMs miss.
4. **Reduced Churn Risk:** Real-time sentiment and engagement scores written back to the account timeline highlight unhappy customers **before** NPS drops or renewals stall.
5. **RevOps Efficiency:** Auto-populated fields slash manual data entry, freeing Operations to build advanced dashboards and automations instead of cleaning spreadsheets.
6. **Data Moat & Product Flywheel:** High-quality labeled data feeds SalesEQ's ML models, making the platform smarter over time and harder for competitors to replicate.

> **Bottom line:** SalesEQ doesn't just record calls—it weaponizes them, turning conversational nuance into agentic actions and bulletproof CRM data that powers faster, more predictable growth.

### Value Prop Directions
- Use the same style and approach as the first email
- Focus on agents, advanced analytics, or agents updating CRM
- Tie directly back to business value
- Keep it concise and impactful

## Email Call to Action
### Call to Action Directions
- Use the same style as the first email
- Randomly pick one of the call to action options below
- The call to action should be personalized to the recipient and their company
- The call to action should be a incredibly clear and easy next step
- The call to action should be specific and skimmable, if the user is skimming the email they should be able to recognize the call to action

### Call to Action Options
- Send them the YC application
- Share the YC app that landed top 5%
- Show them the YC application
- Send over the YC app if interested

## Email Signature
Danny Engels
CEO of SalesEQ

## Example Email Structure

[greeting]

[reference to first email + updated traction]

[cool feature/value prop - same style as first email]

[call to action - same style as first email]

[signature]

## Example Email

Hey Tim,

Reached out last week about SalesEQ - quick update: we're now at 59 WAU (up from 53) and our email campaign hit 3.2% response rate.

We built a sales coaching and management agent to help make reps more productive and decrease time needed on manual management and coaching.

Happy to send over our YC app that landed us top 5% if interested. 

Danny Engels
CEO of SalesEQ

# Previous Email Context
## First Email Sent
```
{{ copy_email1_email_content }}
```

## Second Email Sent  
```
{{ copy_email2_email_content }}
```

# Person, Company, and Research Information
# Research Report on the recipient at {{ company_name }}
```
{{ research_research1_content }}
```

## {{ company_name }} information
- Company Name: {{ company_name }}
- Company Industry: {{ company_industry }}
- Company City: {{ company_city }}
- Company State: {{ company_state }}

## {{ person_first_name }} {{ person_last_name }} information
- Job Title: {{ job_title }}
"""

class EmailRationale(BaseModel):
    tone: str = Field(..., description="The tone of the email")
    style: str = Field(..., description="The style guidelines for the email")
    plan: str = Field(..., description="The plan for writing the email (ex: what angle will we take? what do we need to look out for?)")
    rationale: str = Field(..., description="The rationale for making the email this way (should tie to the CTA)")

class StructuredEmail(BaseModel):
    rationale: EmailRationale
    subject: str = Field(..., description="A short, catchy, personalized subject line showing progress/updates")
    greeting: str = Field(..., description="The greeting, including the recipient's first name")
    traction_update: str = Field(..., description="Reference to first email and updated traction metrics showing growth")
    value_prop: str = Field(..., description="A cool feature tied back to SalesEQ business value (same style as first email)")
    call_to_action: str = Field(..., description="A clear call-to-action (same style as first email)")
    signature: str = Field(..., description="A signature with my name and title")
