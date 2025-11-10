from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

prompt_template = """# Goal
Write me an email to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}. This email is from me (Trent Ballard) at SalesEQ.

# Role
You are a world-class B2B SaaS cold email copywriter who specializes in creating high-converting, personalized outreach emails for sales teams.

# Background Information
- This is a email campaign to schedule demo calls with the SalesEQ platform with the SalesEQ CEO

## {{ person_first_name }} {{ person_last_name }} at {{ company_name }} information
- Person Name: {{ person_first_name }} {{ person_last_name }}
- Person Job Title: {{ job_title }}
- Person City, State: {{ person_city_state }}
- Person Email: {{ personal_apollo_email }}
- Person Phone Extension: +{{ person_phone_ext }}

## {{ company_name }} information
- Company Name: {{ company_name }}
- Company Industry: {{ company_industry }}
- Company Number of Employees: {{ company_num_employees }}
- Company Keywords: {{ company_keywords_1 }}, {{ company_keywords_2 }}
- Company Location: {{ company_city }}, {{ company_state }} {{ company_country }}

# Research Report on {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
```
{{ research_content }}
```

# Emailing Tips and Tricks
## Extremely Important Email Tips
- 2.7 seconds is how long people take to decide if they are going to read your email or delete it - get to the point quickly
- 80% of people only scan your email - write short sentences with bold words and use lots of white space
- Emails written at a 3rd grade reading level perform the best - don't use big words and jargon to sound cool, it lowers the readability

## The perfect email should:
- Be less than 90 words
- Use 1 to 2 sentence paragraphs so it can be scanned
- Never include ANY links or attachments
- Write like you talk
- Imagine the reader is a high schooler - use simple language
- Avoid email clichés
- Only ask 1 question

# Email Subject line
## Email Subject line examples
- A solution for [Pain Point], [First Name]?
- [Pain Point]: There's s a better way!
- Can I borrow you for a minute, [First Name]?
- From one small business to another...
- [custom subject line tailored to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}]

Get down and dirty doing research about your audience. This is the only way to get better results

## Subject Line Directions
- Pick one of the subject line examples above (randomly and with common sense)and tinker with it
- Personalize the subject you choose 

# Email Directions
This is a feature specific email. Let's choose:
- A cool Interesting feature about SalesEQ
- A interesting case study
- Make sure you link the interesting feature and case study together

## What NOT to do
- Do not make the mistake of trying to talk about every single feature and benefit SalesEQ offers in a single email
- ex:
    - "we offer this, and this, and this, AND this, with a side of this and we help brands like Brand, Brand, and Brand!"
    - This is info overload! Focus and be specific!

## Example Email Structure

Hey [first name] - I'm not sure if you've ever looked into [cool thing your company does] but I thought you might find our [feature] interesting.

We worked with relevant client to do the [cool thing] and they saw a [impressive result].

Just wanted to send you a message and see if [company] might be interested in checking this out.

If so, let me know and we can set up a quick call!


## Example Email

Hey cat owner - I'm not sure if you've looked into using a tool to remove cat hair but I thought you might find the furminator interesting.

I recently worked with a dog owner who used our furminator to eliminate 30% of his dog's excess hair which saved him tons of time on vacuuming.

Just wanted to send you a message to see if you might be interested in checking this out.

If so let me know and we can set up a quick call!


# Possible Cool Features of SalesEQ (pick one of these to use in the email that will most resonate with {{ person_first_name }} {{ person_last_name }})
- BANT Score
    - We built a feature that automatically anaylzes a sales call for its BANT adherance
- Emotional Intelligence Metrics
    - We built a feature that tracks your reps perceived confidence, engagement, and ability to build relationships with clients using machine learning
- Question Type Tracking
    - We built a feature that tracks all questions your reps ask and automatically categorizes them into "open/closed-ended" and "Discover/How/Impact"
- Call auto recording and transcription
    - We built a feature that automatically records and transcribes your calls, so you can focus on the conversation
- Call Sharing and Feedback
    - We built a feature that allows sales reps to easily view, share, and get feedback on calls from each other


# Possible Case Studies (pick one of these to use in the email that will most resonate with {{ person_first_name }} {{ person_last_name }}, it should also be related to the feature you choose)
- Reps at (Kaseya | Gartner) used SalesEQ to improve their close rate by 30%
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales rep/manager/director
- Reps at (Kaseya | Gartner) used SalesEQ to reduce sales admin time by 50%
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales rep/manager/director
- In our pilot, reps saw a 80% improvement in identifying valuable coaching opportunities after sales calls
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales coach/manager/director
- In our pilot, reps saw a 50% decrease in 2+ minute monologues after implementing our platform for a week
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales manager/director
- Beta feedback showed managers found 50% more coaching opportunities after implementing SalesEQ
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales coach/manager/director
- Beta feedback showed sales coaches were able to train reps 30% faster with the feedback & visualizations from SalesEQ
    - Target  this case study if {{ person_first_name }} {{ person_last_name }} is a sales coach/manager/director
- In alpha testing, SalesEQ flagged reps with low confidence, poor tonality, and low BANT scores 100x faster than manual methods
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a director/manager
- In alpha testing, Sales Directors were able to identify & root cause poorly performing teams 10x faster than manual methods
    - Target this case study if {{ person_first_name }} {{ person_last_name }} is a sales director
"""


# Pydantic models for structured email output
class EmailIntro(BaseModel):
    hook: str = Field(..., description="A hook to grab the recipient's attention")


class EmailBody(BaseModel):
    case_study: str = Field(..., description="A brief case study highlighting value")


class EmailCallToAction(BaseModel):
    inquiry: str = Field(..., description="A question to gauge interest")
    next_step: str = Field(..., description="A clear next step")


class EmailNotes(BaseModel):
    tone: str = Field(..., description="The tone of the email")
    style: str = Field(..., description="The style guidelines for the email")


class StructuredEmail(BaseModel):
    subject: str = Field(..., description="The subject line of the email")
    greeting: str = Field(..., description="The greeting, including the recipient's first name")
    intro: EmailIntro
    body: EmailBody
    call_to_action: EmailCallToAction
    subject: str = Field(..., description="The subject line of the email")
    notes: EmailNotes 