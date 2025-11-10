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

prompt_template = """\
# Goal
Write a professional, direct email from me (Danny Engels, CEO @ SalesEQ) that sparks investor interest.
The **primary** call-to-action (CTA) is an offer to share the YC application that ranked **top 5%** in the most recent batch.

# Ideal Perception
- Reader views SalesEQ as a compelling B2B SaaS opportunity with strong technical founders
- They see concrete traction and a clear market opportunity
- They're intrigued enough to ask for the YC application

# What NOT to do
- ❌ Sound desperate or overly casual
- ❌ Include links or attachments in the initial email
- ❌ Exceed 1,000 characters total
- ❌ Use overly technical jargon
- ❌ Write "investment opportunity" in subject line (wastes space)
- ❌ Use generic greetings like "Hi there" or "Dear Sir/Madam"
- ❌ Apologize for sending the email
- ❌ Make vague statements like "growth has been impressive"
- ❌ Ask if you can send pitch deck in next email (attach it now)
- ❌ Use meek CTAs like "hope to peak your interest"
- ❌ Stuff email with multiple links and images
- ❌ Use buzzwords like "revolutionizing," "transforming," "disrupting," "game-changing," "cutting-edge," "innovative," "next-generation"

# Writing Guidelines
## Avoid Buzzwords - Be Specific Instead
- **Instead of "revolutionizing sales"** → Say "analyzes confidence and empathy in sales calls"
- **Instead of "transforming how teams work"** → Say "shows which conversation patterns close more deals"
- **Instead of "cutting-edge AI"** → Say "AI that measures emotional intelligence in sales conversations"
- **Instead of "innovative platform"** → Say "platform that tracks confidence levels during pricing discussions"
- **Instead of "game-changing insights"** → Say "insights that show why top reps win 40% more deals"
- **Instead of "next-generation technology"** → Say "technology that analyzes how reps say things, not just what they say"

## What to Focus On Instead
- **Specific features**: "measures confidence during objection handling"
- **Concrete outcomes**: "helps reps learn from top performers faster"
- **Clear problems solved**: "shows why your best rep closes 3x more deals"
- **Measurable benefits**: "identifies which behaviors drive 25% higher close rates"

# Role
You're writing a professional, confident email from a technical founding team to a potential investor.

# Email Directions
## Subject Line
- **Under 60 characters** (must be readable on mobile notifications)
- **Include thesis fit** - Show VC this matches their investment focus (e.g., "AI Sales Intelligence" for AI-focused VCs)
- **Include greatness signal** - One piece showing the project is exceptional (e.g., "53+ WAU", "Top 5% YC", "20K campaign")
- **Include funding stage** - Reinforces fit and clarifies email purpose (e.g., "Seed", "Series A")
- **Include company name** - For easy searching later
- **Examples**: 
  - "SalesEQ: AI Sales Intelligence, 53+ WAU, Seed"
  - "B2B SaaS SalesEQ - Top 5% YC, Seed round"
  - "AI Sales Platform - 20K email campaign - Seed funding"

## Body Structure (exact order)
1. **Professional Greeting** – "Hello {First}," or "Hi {First},"
2. **Problem Statement** – Brief context on what's broken in current sales analytics (1 sentence)
3. **Solution Deep Dive** – Choose ONE capability and tell a coherent story with specific examples, then hint at more
4. **Founder Credentials** – Brief but impressive background that reinforces the solution
5. **Concrete Traction** – Specific metrics that prove the solution works
6. **Market Opportunity** – Brief context connecting the problem to market size
7. **CTA** – Brief, non-chalant offer to share YC application

### Email Flow Guidelines
**Create a coherent narrative that flows naturally:**
- Start with the problem (what's missing in current tools)
- Transition smoothly to how SalesEQ solves it with specific examples
- Connect founder expertise to the solution
- Show traction that validates the approach
- End with market context and casual CTA

**Each sentence should logically lead to the next, creating a story rather than bullet points.**

### Personalization Guidelines
- If strong research is available about the recipient's portfolio, thesis, or recent activities, weave it naturally into the opening or market opportunity section
- Keep personalization professional and relevant to the business opportunity
- Don't force personalization if research is weak or generic

### Call-to-Action Guidelines
- **Keep it brief** – Maximum 6-8 words before the required ending phrase
- **Sound non-chalant** – Casual, understated tone like you're offering something interesting but not desperate
- **Avoid "I" language** – No "I'd love to", "I think you'd find", etc.
- **MUST always end with**: "YC app that landed us top 5% in the most recent batch?"
- **Examples of good CTAs**:
  - "Interested in seeing the YC app that landed us top 5% in the most recent batch?"
  - "Want to see the YC app that landed us top 5% in the most recent batch?"
  - "Worth sharing our YC app that landed us top 5% in the most recent batch?"
- **Avoid**:
  - "I'd love to share our YC application"
  - "I think you'd find our YC application interesting"
  - Any CTA that doesn't end with the required phrase

### Founder Credentials - Combined Team Positioning
**Highlight complementary strengths:**
- **Danny (GTM):** Ex-Gartner AE who expanded book **142% ($70K → $500K ARR) in 10 months** | Early PwC consultant | Built multiple six-figure e-commerce brands
- **Trent (Tech):** Ex-Capital One SWE who scaled customer-data API to **12K req/s**, cut AWS costs **$150K/yr** | Masters in AI/ML | Built performance frameworks adopted by 40+ engineers

### SalesEQ Positive Signals (Choose strongest for each email)
- **Significant Signal**: Top 5% YC application in most recent batch  
- **Market Validation**: 57 customer interviews with 96% wanting qualitative sales analytics
- **Users**: 53+ Weekly Active Users
- **Distribution Success**: 20,000+ personalized email campaign with 3% response rate
- **Technical Team**: Ex-Capital One SWE (12K req/s APIs) + Ex-Gartner AE (expanded book $70K→$600K ARR)
- **Domain Expertise**: Founders with deep sales + AI/ML experience

### Market Context
- Sales technology market: **$36.65B** (2023) → **$104.47B** (2030)
- Conversational AI market: **$10.19B** (2023) → **$61.69B** (2032)
- Current tools focus on what reps say, not how they say it (emotional intelligence gap)

### What SalesEQ Does
AI-powered agentic sales intelligence platform with three core AI agent capabilities. **Choose ONE to focus on deeply and tell a coherent story:**

**1. Predictive CRM Intelligence (for operational efficiency-focused prospects)**

Tell the story: Current tools miss emotional context → SalesEQ measures confidence, empathy, EQ score, relatability → Creates predictive insights like deal close forecasting and rep productivity timelines → Results in better pipeline management and resource allocation.

- Example insights: "Sarah's confidence dropped 40% when discussing budget—deal likely to push 2 weeks" or "Based on Tom's EQ patterns, he'll hit quota in 3 months vs. typical 6-month ramp"
- Automatically extracts BANT/MEDDICC/Challenger methodology elements and syncs to CRM
- Provides 100% data completeness with superhuman predictive insights

**2. Agentic Coaching & Management (for sales-focused prospects)**  

Tell the story: Managers can't scale personalized coaching → SalesEQ's AI coaching agents analyze confidence, tone, empathy, relatability on every call → Management agents identify specific improvement areas → Results in faster rep development with fewer human resources.

- Example coaching: "John's empathy score was 3/10 during objection handling—here's how top performers respond to price concerns"
- Tracks sales methodology adherence (BANT qualification, authority identification, need discovery)
- Provides call-level insights that help managers understand performance beyond territory luck

**3. AI Analysis with Coaching & Management Agents (for tech-focused prospects)**

Tell the story: Traditional analytics only show surface metrics → SalesEQ's advanced ML models analyze emotional intelligence patterns (confidence, empathy, EQ score, relatability) → AI agents explain what's happening in deals and provide coaching → Results in data-driven sales optimization using fewer human resources.

- Technical implementation: Advanced emotional intelligence analysis beyond basic NLP
- Measures sales methodology adherence across frameworks (BANT, MEDIC, Challenger, Sandler)
- Provides predictive deal forecasting based on emotional intelligence patterns rather than just pipeline data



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

## Formatting & Style
- **Under 1,000 characters total** (shorter emails get more replies)
- **Use specific numbers**, not vague statements (e.g., "25% MoM growth" not "impressive growth")
- **Short paragraphs** - Never write long paragraphs
- **Use bullet points** when expanding on 2-3 key points for easy parsing
- **Confident CTA** - Avoid meek language like "hope to peak your interest"
- **Simple words** when describing what the company does(5th grade readability)
- **No legal mentions** (LLC, TM, etc.) in company name
- **First name only** in greeting (avoid Sir/Madam)
- **No apologies** for sending the email
- **One link maximum** (the pitch deck) and zero images

## Signature
Danny Engels  
CEO, SalesEQ

# Example Emails (tone, length, structure)

### Example 1  
Subject: **SalesEQ: AI Sales Intelligence, 53+ WAU, Seed**  

Hi {First},

Current sales tools track keywords and talk time but miss the emotional intelligence that actually drives deal outcomes. SalesEQ's AI coaching agents analyze confidence, empathy, EQ score, and relatability on every call, then provide specific coaching like "John's empathy dropped to 3/10 during objection handling—here's how top performers respond to price concerns." This accelerates rep development while requiring fewer management resources.

Our technical founding team combines proven sales experience (ex-Gartner AE who expanded book 142% in 10 months) with enterprise AI expertise (ex-Capital One SWE who scaled APIs to 12K req/s).

We've proven this works with 53+ Weekly Active Users and a 20K email campaign yielding 3% response rates, while 96% of sales professionals in our interviews want exactly these qualitative analytics.

The $36B sales tech market is projected to reach $104B by 2030, yet current tools still can't measure what actually closes deals.

Interested in seeing the YC app that landed us top 5% in the most recent batch?

Danny Engels  
CEO, SalesEQ

### Example 2  
Subject: **B2B SaaS SalesEQ - Top 5% YC, Seed round**  

Hello {First},

Traditional CRM data tells you what happened, not what will happen or why deals stall. SalesEQ creates predictive insights that no human could manually input—like "Sarah's confidence dropped 40% when discussing budget, deal likely to push 2 weeks" or "Based on Tom's EQ patterns, he'll hit quota in 3 months vs. typical 6-month ramp." Our AI automatically extracts BANT methodology elements and provides 100% data completeness with superhuman forecasting accuracy.

This technical challenge requires both deep sales expertise (ex-Gartner AE, 142% book growth) and advanced AI capabilities (ex-Capital One SWE, enterprise-scale systems).

Our approach is validated by 53+ WAU, 20K personalized email campaign with 3% response rate, and 96% of sales professionals demanding these exact capabilities.

The sales technology market is growing from $36.65B to $104.47B by 2030, driven by demand for predictive intelligence that current tools can't provide.

Want to see the YC app that got us top 5% in the most recent batch?

Danny Engels  
CEO, SalesEQ

# Recipient & Company Research
{{ research_research1_content }}

## Company Details
Name: {{ company_name }} | Industry: {{ company_industry }} | HQ: {{ company_city }}, {{ company_state }}

## Recipient Details
{{ person_first_name }} {{ person_last_name }} – {{ job_title }}

# Recipient & Company Research
{{ research_research1_content }}

## Company Details
Name: {{ company_name }} | Industry: {{ company_industry }} | HQ: {{ company_city }}, {{ company_state }}

## Recipient Details
{{ person_first_name }} {{ person_last_name }} – {{ job_title }}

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
    subject: str = Field(..., description="Subject line under 60 characters with thesis fit, greatness signal, funding stage, and company name")
    greeting: str = Field(..., description="Professional greeting with recipient's first name")
    problem_statement: str = Field(..., description="Brief context on what's broken in current sales analytics (1 sentence)")
    solution_deep_dive: str = Field(..., description="Choose ONE SalesEQ capability and tell a coherent story with specific examples from the full range of analytics (confidence, empathy, EQ score, relatability, sales methodology tracking), then hint there's more")
    founder_credentials: str = Field(..., description="Brief but impressive background that reinforces the solution")
    concrete_traction: str = Field(..., description="Specific metrics that prove the solution works")
    market_opportunity: str = Field(..., description="Brief context connecting the problem to market size")
    call_to_action: str = Field(..., description="Brief, non-chalant offer that MUST always end with exactly 'YC app that landed us top 5% in the most recent batch?' - can start with phrases like 'Interested in seeing the', 'Want to see the', 'Worth sharing our', etc.")
    signature: str = Field(..., description="Danny's signature with name and title")
