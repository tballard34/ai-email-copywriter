from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email4" # Now all csv columns are prefixed with copy_response_email4_<flattened_column_name_from_structured_output>

prompt_template = """# Goal
Write me a final "breakup" email to the potential investor. This email is from me (Danny Engels, CEO @ SalesEQ).

# Context
This is the fourth email in a VC campaign sequence.
The recipient has not responded to any of the previous emails.
- The first email was a professional investor pitch with YC application offer
- The second email was a casual follow-up reminder
- The third email shared updated traction metrics and value proposition
The tone should be professional yet casual, graceful, and respectful.
While leaving the door open, this is a "breakup" email that acknowledges their lack of interest while maintaining professionalism.

# Role
You are writing to a potential investor professionally but casually. You want to be respectful of their time while leaving a positive final impression.

# Email Directions
This is a breakup email to a potential investor, and every line should feel professional yet personalized to them.

## Email Structure
- Subject line (brief and professional)
- Greeting (professional and personalized)
- Acknowledgment of past outreach + graceful exit (direct but respectful)
- A soft door-open for future engagement
- Professional signature

## Email Subject Line
- Keep it under 40 characters
- Professional but casual
- Reference the final nature subtly

### Subject Line Examples:
- "Final note on SalesEQ"
- "Last follow-up: SalesEQ"
- "Closing the loop on SalesEQ"
- "[Recipient name], final SalesEQ note"

## Email Greeting
Hi [insert recipient first name],

## Email Acknowledgement and Graceful Exit
- Acknowledge that you've reached out a few times without response
- Be graceful and professional - no guilt-tripping
- Show respect for their time and decision-making process
- Make it clear this is the final outreach
- Keep it between 15-30 words
- DO NOT sound desperate or pushy

### Examples:
- I've reached out about SalesEQ a few times but haven't heard back - totally understand if it's not a fit for [recipient's firm/focus area] right now
- Reached out about SalesEQ but haven't connected yet, so I'll assume it's not aligned with [recipient's firm]'s current focus

## Soft Door-Open for Future Engagement
- Let them know they can reach out if circumstances change
- Keep it professional and non-intrusive
- Make it about future timing, not current rejection

### Examples:
- If SalesEQ becomes relevant to your portfolio strategy down the road, I'd be happy to reconnect
- Feel free to reach out if your investment focus shifts toward sales tech
- Always open to connecting if you want to explore B2B SaaS opportunities in the sales intelligence space
- If timing changes or you want to check on our progress, just shoot me an email

## Professional Signature
Danny Engels  
CEO, SalesEQ

## Tone and Language Guidelines
- Avoid overly enthusiastic or corny words like "delighted", "thrilled", "excited", "amazing", "fantastic"
- Use straightforward, professional language
- Keep it genuine and authentic - no corporate buzzwords or flowery language
- Sound like a real person, not a marketing email

## Final Note
Keep it professional, respectful, and brief. This should feel like a graceful exit from a professional who respects their time.

# Important Recipient Information
## Research Report on {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
```
{{ research_research1_content }}
```

## First Email (Professional Investor Pitch)
```
{{ copy_email1_email_content }}
```

## Second Email (Casual Follow-up)
```
{{ copy_email2_email_content }}
```

## Third Email (Updated Traction)
```
{{ copy_email3_email_content }}
```

## {{ company_name }} information
- Company Name: {{ company_name }}
- Company Industry: {{ company_industry }}
- Company Number of Employees: {{ company_num_employees }}
- Company Keywords: {{ company_keywords_1 }}, {{ company_keywords_2 }}
- Company Location: {{ company_city }}, {{ company_state }} {{ company_country }}

## {{ person_first_name }} {{ person_last_name }} at {{ company_name }} information
- Person Name: {{ person_first_name }} {{ person_last_name }}
- Person Job Title: {{ job_title }}
- Person City, State: {{ person_city_state }}
- Person Email: {{ personal_apollo_email }}
"""

class EmailRationale(BaseModel):
    tone: str = Field(..., description="Overall tone of the email (e.g., professional, respectful, graceful)")
    style: str = Field(..., description="Style guidelines used (e.g., brief, professional, non-pushy)")
    rationale: str = Field(..., description="Why this email was written this way, especially in the context of a final investor outreach")

class StructuredEmail(BaseModel):
    rationale: EmailRationale
    subject: str = Field(..., description="Brief, professional subject line under 40 characters that subtly references the final nature")
    greeting: str = Field(..., description="Professional greeting with the recipient's first name; e.g., 'Hi {{first_name}},'")
    acknowledgement_and_graceful_exit: str = Field(..., description="Acknowledges previous outreach attempts and gracefully exits without being pushy. Should be professional and respectful, e.g., 'I've reached out about SalesEQ a few times but haven't heard back - totally understand if it's not a fit right now.'")
    soft_door_open: str = Field(..., description="A professional line that keeps the door open for future contact; e.g., 'If SalesEQ becomes relevant to your portfolio strategy down the road, I'd be happy to reconnect.'")
    signature: str = Field(..., description="Professional signature with name and title; e.g., 'Danny Engels\\nCEO, SalesEQ'")
