from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email1"  # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

# system_prompt = """You are a copywriter for SalesEQ. You are writing an email to a potential customer at their company.

# You are writing an email to a potential customer at their company.
# """

prompt_template = """# Goal
Write me an email to the email recipient at their company. This email is from me (Danny Engels) at SalesEQ. The email is meant to generate interests from investors. The call to action should be about showing the investor how the product works.

# Ideal Perception
- We want the email recipient to be interested in the product and want to learn more
- The call to action should be offering to explain more about the product
- All value props should be focused on agents, advanced analytics, or agents updating CRM to ensure accurate sales data
- All value props should be tied directly back to business value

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
- Personalized Hook
- How we are creating value/Value Prop
- Call to Action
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
- [Recipient] + SalesEQ
- update: saleseq and [company name]
- [name], thoughts on saleseq?
- [custom subject line tailored to the recipient at [insert recipient company]]

### The best subject lines:
- NUMBER ONE THING: Get the person to open the email
- Highlighting a mutual connection
- Are short and concise (less than 4 words TOTAL)
- Talk about pain points
- Are Personalized to the recipient and their company
- Avoid clickbait

### Subject Line Directions
- Pick one of the subject line examples above (randomly and with common sense) and tinker with it
- Personalize the subject you choose to the recipient and their company
- Use the research report to help you personalize the subject line
- The subject line should be related to the email content

## Email Greeting
hey [insert recipient first name],

## Email Personalized Hook
### Personalized Hook options
- An observation about the recipient or their company
- Sometimes a question works well that makes them think
- Must be personalized to the recipient and their company
- Can be a personal connection I have with the other person (people, work, hobbies, etc)
- Can loop in a feature of SalesEQ that is relevant to the recipient and their company

### Example Personalized Hook
	•	Loved your take on AI moats on [Podcast]
	•	Congrats on [Portfolio_Company]’s Series B raise!
	•	Saw your thread on shrinking sales cycles
	•	Noticed your new fund’s B2B SaaS focus
	•	Enjoyed your Medium post on product-led growth
	•	CEO background resonated—operator empathy is rare
	•	Insightful comments at [Conference] panel yesterday
	•	Saw you leading [Sector] bets for [Fund]
	•	Impressed by your exit with [Company_Sold]
	•	Congrats on Forbes Midas List ranking
	•	Appreciate your thesis on defensible data
	•	We share a passion for revenue analytics
	•	Your conviction in AI agents stood out
	•	Noticed you mentored founders at [Accelerator]
	•	Loved your book rec in yesterday’s newsletter
	•	Your curiosity about conversation intelligence caught eye
	•	Saw portfolio doubling down on RevOps tech
	•	Kudos on closing Fund IV last month
	•	Heard your KPI philosophy on [Clubhouse_Room]
	•	Agree with your “fast feedback loops” mantra
	•	Impressed by your health-tech pattern recognition
	•	Enjoyed your AMA on market timing
	•	Admired how you scaled [Portfolio_Company] post-PMF
	•	Saw you keynoted at [Event]—stellar insights on GTM

Note: these only work if they are personalized to the recipient and their company. I'm just listing for inspiration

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
6. **Data Moat & Product Flywheel:** High-quality labeled data feeds SalesEQ’s ML models, making the platform smarter over time and harder for competitors to replicate.

> **Bottom line:** SalesEQ doesn’t just record calls—it weaponizes them, turning conversational nuance into agentic actions and bulletproof CRM data that powers faster, more predictable growth.

### Personalized Hook Directions
- It should be incredibly personalized to the recipient and their company, they should read it and know we did our research about them
- It should not contain the words "I" or "me", it is about the recipient and their company they are the reader
- A good hook should be short and to the point
- It should not obey typical email etiquette or cliches
- Should flow into the rest of the email well


## Email Call to Action
### Call to Action Directions
- Randomly pick one of the call to action options below
- The call to action should be personalized to the recipient and their company
- The call to action should be a incredibly clear and easy next step
- The call to action should be specific and skimmable, if the user is skimming the email they should be able to recognize the call to action

### Call to Action Options
- Setup a call
- Send them a calendar invite
- Demo website of the product if they're interested
- Send them a loom video to demo the product

## Email Signature
Danny Engels
CEO of SalesEQ

## Example Email Structure

[greeting]

[personalized hook]

[cool feature/value prop]

[call to action]

[signature]


## Example Email

Hey Tim,

Loved your appearance on the 20VC podcast recently, specifically your thoughts on agents.

We built a sales coaching and management agent to help make reps more productive and decrease time needed on manual management and coaching.

Happy to send a quick loom showing how if interested. 

Danny Engels
CEO of SalesEQ

# Person, Company, and Research Information
# Research Report on the recipient at {{ company_name }}
```
{{ research_research1_content }}
```

## {{ company_name }} information
- Company Name: {{ company_name }}
- Company Industry: {{ company_industry }}
- Company Number of Employees: {{ company_num_employees }}
- Company Keywords: {{ company_keywords_1 }}, {{ company_keywords_2 }}
- Company Location: {{ company_city }}, {{ company_state }} {{ company_country }}

## The recipient at {{ company_name }} information
- Person Name (recipient): {{ person_first_name }} {{ person_last_name }}
- Person Job Title (recipient): {{ job_title }}
- Person City, State (recipient): {{ person_city_state }}
- Person Email (recipient): {{ personal_apollo_email }}
"""


class EmailRationale(BaseModel):
    tone: str = Field(..., description="The tone of the email")
    style: str = Field(..., description="The style guidelines for the email")
    plan: str = Field(..., description="The plan for writing the email (ex: what angle will we take? what do we need to look out for?)")
    rationale: str = Field(..., description="The rationale for making the email this way (should tie to the CTA)")


class StructuredEmail(BaseModel):
    rationale: EmailRationale
    subject: str = Field(..., description="A short, catchy, personalized subject line")
    greeting: str = Field(..., description="The greeting, including the recipient's first name")
    personalized_hook: str = Field(..., description="A personalized hook to grab the recipient's attention")
    value_prop: str = Field(..., description="A cool feature tied back to SalesEQ business value")
    call_to_action: str = Field(..., description="A clear call-to-action")
    signature: str = Field(..., description="A signature with my name and email")
