from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "email2" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

system_prompt = """
You are a copywriter for a company called SalesEQ. You are writing a follow up email to a potential customer.
"""

prompt_template = """# Goal
Write me a follow up email to the recipient. This email will be a reply to the first email you sent them.

# Role
You are talking to someone casually over email. You are tying to resonate with them and help them.
This email is from me (Trent Ballard) at SalesEQ

# Email Directions
## Email Structure
- Subject line
- Greeting
- follow up
- call to action
- signature

## Email Greeting
hey [recipient first name]

## Email follow up
### Follow up Directions
- Randomly pick one of the examples below to base your follow up off of
- The follow up should be a short and to the point follow up to the first email
- The follow up should be personalized to the recipient and their company
- The follow up should flow/tie into the first email
- The follow up should be no more than 1 sentence

### Follow up Examples
- Following up to see if [feature from first email] is something that could be helpful for your team
- Bumping you to see if you've had a chance to review [feature from first email]
- With [insert company] doing things in with [insert industry/space that is intersection with what the company does and a SalesEQ feature] I figured the above [insert something from first email] could be helpful for you

## Email Call to Action
### Call to Action Directions
- Randomly select one of the CTAs from the options list below, generally pick the one that best fits the recipient, be EXTREMELY random with your selection
- Modify this call to action should be personalized to the recipient and their company
- The call to action should be a incredibly clear and easy next step
- The call to action should be specific and skimmable, if the use is skimming the email they should be able to recognize the call to action
- The call to action to flow from the first email we are replying to

### Call to Action Options (simple)
- Respond "chat" if you'd be open to a quick chat with one of our founders
- Respond "sure" if you want to set up a quick intro call to discuss this with one of our founders
- Let me know and I can send you a 15 minute calendar link with one of our founders
- Our CEO recorded a brief Loom video demonstrating the product—I can send that over if you'd like a quick look
- Respond "no" if your not interested and respond "demo" for instant access to the sandbox site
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
hey [insert recipient first name],

Following up to see if reducing 2+ minute monologues by 50% is something that could be helpful for your team.

[insert call to action from above]

Trent Ballard
CTO of SalesEQ
```

# Important Recipient Information
## Research Report on {{ person_first_name }} {{ person_last_name }} at {{ company_name }}
```
{{ research_research1_content }}
```

## First Email
```
{{ writer_email1_email_example }}
```

## {{ person_first_name }} {{ person_last_name }} at {{ company_name }} information
- Person Name (recipient): {{ person_first_name }} {{ person_last_name }}
- Person Job Title (recipient): {{ job_title }}
- Person City, State (recipient): {{ person_city_state }}
- Person Email (recipient): {{ personal_apollo_email }}

## {{ company_name }} information
- Company Name: {{ company_name }}
- Company Industry: {{ company_industry }}
- Company Number of Employees: {{ company_num_employees }}
- Company Keywords: {{ company_keywords_1 }}, {{ company_keywords_2 }}
- Company Location: {{ company_city }}, {{ company_state }} {{ company_country }}
"""


class EmailRationale(BaseModel):
    tone: str = Field(..., description="The tone of the email")
    style: str = Field(..., description="The style guidelines for the email")
    rationale: str = Field(..., description="The rationale for making the email this way")

class StructuredEmail(BaseModel):
    rationale: EmailRationale
    greeting: str = Field(..., description="The greeting, including the recipient's first name")
    follow_up: str = Field(..., description="A follow up to the first email")
    call_to_action: str = Field(..., description="A clear short call-to-action")
    signature: str = Field(..., description="A signature with my name and email")
