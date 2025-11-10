from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email4" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

prompt_template = """# Goal
Write me a final "breakup" email to the recipient. This email is from me (Trent Ballard) at SalesEQ.

# Context
This is the fourth email in a sequence.
The recipient has not responded to any of the previous emails.
- The first email was a feature email
- the second email was a short reply to the first email
- the third email was a case study email
The tone should be casual, human, and self-aware.
While leaving the door open, this is a "breakup" email, make the person feel some guilt for not responding, but also act respectfully.

# Role
You are talking to someone casually over email. You are trying to resonate with them and help them. Write like a real person.

# Email Directions
This is a breakup cold email, and every line should feel like it was written just for the recipient, personlized to them.

## Email Structure
- Greeting (friendly and personalized)
- Acknowledgment of past outreach + breakup line (direct but respectful)
- A personalized well-wish or compliment
- A soft call to action if they're interested
- An open door for future re-engagement
- Signature

## Email Greeting
hey [insert recipient first name]

## Email Acknowledgement and Breakup Line
- Ramdomply pick one of the examples below to base your acknowledgement and breakup line off of (follow this example pretty closely)
- Add a pesonal piece to this that is unique to the recipient
- Use a humorous tone, make it funny by joking about the recipient not responding and not liking me or AI Emotional Intelligence (see the examples below)
- Make them feel BAD for not responding
- Acknowledge that you've reached out a few times
- Make it personal and human
- Make it more than 14 words and less than 27 words
- DO NOT say that you understand, get it, or its ok that they haven't responded

### Examples:
- I've dropped a few notes, but you either you don't like me or your too busy [doing something the recipient does at their company related to their industry and job title]
- Haven't seen a reply, you must think AI emotional intelligence is stupid and this isn't a priority at [recipient's company]
- Not seeing a response, so I'll assume improving [Sales metric personlized to the recipient/their company] isn't on the roadmap at [recipient's company]
- Still haven't heard back—figured you're deep in [work related to the recipient's job title] work at [recipient's company], especially with how fast things move in [insert related industry/space]

## Email Personalized Compliment or Wish
- Leave them with a kind, positive note but the compliment should still make it seem like the business needs sales eq to maximize their success
- Make it less than 10 words
- Tailor it to the recipient/their company
- Base it off one of the following examples

### Examples:
- Hoping you crack the [insert something the recipient does at their company related to their industry and job title]] space
- Wishing you the best luck in [what specifically they do in there industry/job title], I messaged my friend in [insert related industry/space] to check you guys out
- Excited to see as you build out [something the recipient does at there company related to their industry and job title] excellence at [recipient's company]

## Soft Call to Action (only if interested)
- Make it low-pressure and frictionless
- Use short, specific wording

### Examples:
- If you're still curious how we can [SalesEQ main value prop], reply “demo” and I'll send more info
- Want to explore this? Reply “yes” and I'll send a calendar link

## Open Door Exit
- Let the recipient know they can reach out anytime
- Should feel graceful and non-intrusive

### Examples:
- If priorities shift at [recipient's company], I'm just an email away
- Doors always open if you ever want to explore how we've helped other [recipient's job title]s improve their team's conversations
- Feel free to reach out if [recipient's company]'s needs around [thing the company could improve in there sales] change down the road
- I know your time's valuable—but I'm here if you ever want to connect
- If [specific pain point related to the recipient's company] becomes a priority later, my door's always open

## Signature
Trent Ballard  
CTO of SalesEQ

## Final Note
Make every line personal. No filler. No templates. Write like a real person.

# Important Recipient Information
## Research Report on {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
```
{{ research_research1_content }}
```

## First Email
```
{{ writer_email1_email_example }}
```

## Second Email (First Email Follow Up)
```
{{ writer_email2_email_example }}
```

## Third Email (new thread)
```
{{ writer_email3_email_example }}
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
    tone: str = Field(..., description="Overall tone of the email (e.g., casual, respectful, self-aware)")
    style: str = Field(..., description="Style guidelines used (e.g., light, human, spintax-compatible, skimmable)")
    rationale: str = Field(..., description="Why this email was written this way, especially in the context of a breakup email")

class StructuredEmail(BaseModel):
    rationale: EmailRationale
    greeting_line_personalized: str = Field(..., description="Greeting with the recipient's first name, matched to time or tone; e.g., 'hey {{first_name}}'")
    acknowledgement_and_breakup_line_personalized: str = Field(...,description="Acknowledges previous attempts and states this will be the last follow-up unless interested. Should be casual and human, e.g., 'I've sent a couple notes but totally get it if now's not the right time.'",)
    personalized_complement_or_wish: str = Field(..., description="A line that offers a light compliment or well wish for the recipient; e.g., 'Rooting for you in all you do' or 'Wishing you big wins this quarter.'")
    soft_call_to_action_if_interested: str = Field(..., description="A very low-friction CTA in case the recipient wants to engage now; e.g., 'Reply demo and I'll send a link.'")
    open_door_exit_personalized: str = Field(..., description="A line that keeps the door open for future contact and shows appreciation for inbox space; e.g., 'You know where to find me if you ever get curious.'")
    email_signature: str = Field(..., description="A professional signature with name and title; e.g., 'Trent Ballard\nCTO of SalesEQ'")
