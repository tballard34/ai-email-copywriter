from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

csv_column_prefix = "subject" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

prompt_template = """# Goal
Write me an subject line to the email below to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}. This email is from me (Trent Ballard) at SalesEQ.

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

# Subject line examples
- A solution for [Pain Point], [First Name]?
- [Pain Point]: There's s a better way!
- Can I borrow you for a minute, [First Name]?
- From one small business to another...
- [custom subject line tailored to {{ person_first_name }} {{ person_last_name }} at {{ company_name }}]

Get down and dirty doing research about your audience. This is the only way to get better results

# Subject Line Directions
- Pick one of the subject line examples above (randomly and with common sense)and tinker with it
- Personalize the subject you choose 

## Email Sent to {{ person_first_name }} {{ person_last_name }} at {{ company_name }} that you are making the subject line for
```
Hey {{ person_first_name }}

{{ copy_response_intro_hook }}

{{ copy_response_body_case_study }}

{{ copy_response_call_to_action_inquiry }}

{{ copy_response_call_to_action_next_step }}

Trent Ballard
Founder @ SalesEQ
```

"""

class StructuredEmail(BaseModel):
    subject: str = Field(..., description="The subject line of the email")
    how_it_is_tailored: str = Field(..., description="The rationale as to how this subject line is tailored to the email and person it is sent to") 
    rationale: str = Field(..., description="The rationale as to why this subject line is a good subject line")