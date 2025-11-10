    from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email3" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

prompt_template = """# Goal
Write me a 3rd email to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}. This email will be a new email thread. It will be focused on a case study we did. When writing this email, assume that {{ person_first_name }} has not seen or responded to the first two emails, and they are seeing this for the first time.

# Role
You are talking to someone casually over email. You are tying to resonate with them and help them.
This email is from me (Trent Ballard) at SalesEQ.

# First Email
```
{{ writer_email1_email_example }}
```

# First Email Follow Up
```
{{ writer_email2_email_example }}
```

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
- follow up
- call to action
- signature

## Email Greeting
hey {{ person_first_name }}

## Email follow up
### Follow up Directions
- The follow up should be a short and to the point follow up to the first email
- The follow up should be personalized to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
- The follow up should flow from the first email
- The follow up should be no more than 1 sentence

### Follow up Examples
- Following up to see if [feature from first email] is something that could be helpful for your team
- Bumping you to see if you've had a chance to review [feature from first email]
- With {{company_name}} doing things in with [insert industry/space that is intersection with {{company_name}} and SalesEQ feature] I figured the above [insert something from first email] could be helpful for you

## Email Call to Action
### Call to Action Directions
- Pick one of the call to action options below
- The call to action should be personalized to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
- The call to action should be a incredibly clear and easy next step
- The call to action should be specific and skimmable, if the use is skimming the email they should be able to recognize the call to action
- The call to action to flow from the first email we are replying to

### Call to Action Options (simple)
- Respond "yes" if you want to set up a quick call to discuss this with one of our founders
- Let me know and I can send you a 15 minute calendar link with one of our founders
- I can send you a loom video to demo the product from our CEO
- Respond "no" if your not interested and respond "demo" if you want a link to our demo website
- [custom personalized call to action]

## Email Signature
Trent Ballard
CTO of SalesEQ

## Example Email Structure

[greeting]

[follow up]

[call to action]

[signature]


## Example Email
### First Email
```
hey Michael,

Have your reps ever struggled with lengthy, ineffective sales monologues? 

Our pilot program showed a 50% reduction in 2+ minute monologues after just one week with SalesEQ's Question Type Tracking.

Interested to see how SalesEQ could streamline your team's conversations?

Let me know—I'd love to schedule a quick demo!

Trent Ballard
CTO of SalesEQ
```

### Follow Up Email
```
hey {{ person_first_name }},

Following up to see if reducing 2+ minute monologues by 50% is something that could be helpful for your team.

Respond "no" if its not something you're interested in and respond "sure" if you'd like a 15 minute demo with one of our founders.

Trent Ballard
CTO of SalesEQ
```
"""


class EmailRationale(BaseModel):
    tone: str = Field(..., description="The tone of the email")
    style: str = Field(..., description="The style guidelines for the email")
    rationale: str = Field(..., description="The rationale for making the email this way")

class StructuredEmail(BaseModel):
    rationale: EmailRationale
    subject: str = Field(..., description="A short, catchy, personalized subject line")
    greeting: str = Field(..., description="The greeting, including the recipient's first name")
    follow_up: str = Field(..., description="A follow up to the first email")
    call_to_action: str = Field(..., description="A clear shortcall-to-action")
    signature: str = Field(..., description="A signature with my name and email")
