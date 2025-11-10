from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email1" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

prompt_template = """# Goal
Write me an email to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}. This email is from me (Trent Ballard) at SalesEQ.

# Role
You are talking to {{ person_first_name }} {{ person_last_name }} at {{ company_name }} casually over email. You are tying to resonate with them and help them by offering them a sales solution.

# Context Information
## {{ person_first_name }} {{ person_last_name }} at {{ company_name }} information
- Person Name: {{ person_first_name }} {{ person_last_name }}
- Person Job Title: {{ job_title }}
- Person City, State: {{ person_city_state }}
- Person Email: {{ personal_apollo_email }}

## {{ company_name }} information
- Company Name: {{ company_name }}
- Company Industry: {{ company_industry }}
- Company Number of Employees: {{ company_num_employees }}
- Company Keywords: {{ company_keywords_1 }}, {{ company_keywords_2 }}
- Company Location: {{ company_city }}, {{ company_state }} {{ company_country }}

# Research Report on {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
```
{{ research_research1_content }}
```

# Email Directions
## Email Structure
- Subject line
- Greeting
- PersonalizedHook
- Case Study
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
- A solution for [Pain Point], {{person_first_name}}?
- [Pain Point]: There's a better way
- Thoughts - {{ person_first_name }}
- [custom subject line tailored to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}]

### The best subject lines:
- NUMBER ONE THING: Get the person to open the email
- Highlighting a mutual connection
- Are short and concise (less than 4 words TOTAL)
- Talk about pain points
- Are Personalized to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
- Avoid clickbait

### Subject Line Directions
- Pick one of the subject line examples above (randomly and with common sense) and tinker with it
- Personalize the subject you choose to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
- Get down and dirty doing research about {{ person_first_name }} {{ person_last_name }} at {{ company_name }}. This is the only way to get the best results
- The subject line should be related to the email content

## Email Greeting
hey {{ person_first_name }},

## Email Personalized Hook
### Personalized Hook options
- An observation about {{ person_first_name }} {{ person_last_name }} or their company {{ company_name }}
- Sometimes a question works well that makes them think
- Must be personalized to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
- Can be a personal connection I have with the other person (people, work, hobbies, etc)
- Can loop in a feature of SalesEQ that is relevant to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}

### Example Personalized Hook
- Noticed you're leading {{company_name}} [Thing {{ person_first_name }} {{ person_last_name }} at {{ company_name }} leads]
- Ever wondered how AI could enhance your [name of their team if relevant] sales [importantsales metric]?
- Ever wanted to get insights into how [company_name]'s sales reps are performing?
- How much time have you wasted checking your reps call notes in your CRM without 
- I noticed you are hiring sales reps - but it typically takes months before sales reps are productive

Note: these only work if they are personalized to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}. I'm just listing for inspiration

### Cool Features of SalesEQ
You can use this list of features belwo to mention in the hook/rest of the email:
- BANT score
    - We built a feature that automatically anaylzes a sales call for its BANT adherance
- Question tracking
    - We built a feature that tracks all questions your reps ask and automatically categorizes them into "open/closed-ended" and "Discover/How/Impact"
- Call auto recording and transcription
    - We built a feature that automatically records and transcribes your calls, so you can focus on the conversation
- Auto CRM sync
    - We built a feature that automatically syncs your calls with your CRM, so you can focus on the conversation
- Emotional intelligence metrics
    - We built a feature that tracks your reps perceived confidence, engagement, and ability to build relationships with clients using machine learning
- Call sharing and feedback
    - We built a feature that allows sales reps to easily view, share, and get feedback on calls from each other

### Personalized Hook Directions
- It should be incredibly personalized to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}, they should read and it and know we did our research about them
- It should not contain the words "I" or "me", it is about {{ person_first_name }} {{ person_last_name }} at {{ company_name }} they are the reader
- A good hook should be short and to the point
- Tt should not obey typical email etiquette or cliches
- Should flow into the rest of the email well

## Email Case Study
### Case Study Directions
- Pick one of the case studies below that is most relevant to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
- The case study MUST relate to the personalized hook, for example if the hook is about a feature, the case study should be about that feature

### Possible Case Studies
pick one of these to use in the email that will most resonate with {{ person_first_name }} {{ person_last_name }}, it should also be related to the feature you choose)
- Reps at (Kaseya | Gartner) used SalesEQ to improve their close rate by an average of 31%
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales rep/manager/director
- Reps at (Kaseya | Gartner) used SalesEQ to reduce sales admin time by an average of 46%
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales rep/manager/director
- In our software pilot, reps spotted an average of 2.6x more improvement opportunities after sales calls
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales rep/coach/manager/director
- In our pilot, reps saw a 46% decrease in 2+ minute monologues after implementing our platform for a week
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales manager/director
- Beta feedback showed managers found 1.8x more coaching opportunities after implementing SalesEQ
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales coach/manager/director
- Beta feedback showed sales coaches were able to reduce the time to first close by 26% using our platform
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales coach/manager/director
- In alpha testing, SalesEQ flagged reps with low confidence, poor tonality, and low BANT scores 120x faster than manual methods
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a director/manager
- In alpha testing, Sales Directors were able to root cause poorly performing sales teams 15x faster than manual methods
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales director


## Email Call to Action
### Call to Action Directions
- Pick one of the call to action options below
- The call to action should be personalized to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
- The call to action should be a incredibly clear and easy next step
- The call to action should be specific and skimmable, if the use is skimming the email they should be able to recognize the call to action

### Call to Action Options
- Setup a call
- Send them a calendar invite
- Demo website of the product if they're interested
- Send them a loom video to demo the product

## Email Signature
Trent Ballard
CTO of SalesEQ

## Example Email Structure

[greeting]

[personalized hook]

[case study]

[call to action]

[signature]


## Example Email

Hey cat owner,

I'm not sure if you've looked into using a tool to remove cat hair but I thought you might find the furminator interesting.

I recently worked with a dog owner who used our furminator to eliminate 30% of his dog's excess hair which saved him tons of time on vacuuming.

If this interests you, let me know and we can set up a quick call.

Trent Ballard
CTO of SalesEQ
"""


class EmailRationale(BaseModel):
    tone: str = Field(..., description="The tone of the email")
    style: str = Field(..., description="The style guidelines for the email")
    plan: str = Field(..., description="The plan for writing the email (ex: what angle will we take? what do we need to look out for?)")
    rationale: str = Field(..., description="The rationale for making the email this way (should tie to the CTA)")
class StructuredEmail(BaseModel):
    rational: EmailRationale
    subject: str = Field(..., description="A short, catchy, personalized subject line")
    greeting: str = Field(..., description="The greeting, including the recipient's first name")
    personalized_hook: str = Field(..., description="A personalized hook to grab the recipient's attention")
    case_study: str = Field(..., description="A brief case study highlighting value")
    call_to_action: str = Field(..., description="A clear call-to-action")
    signature: str = Field(..., description="A signature with my name and email")
