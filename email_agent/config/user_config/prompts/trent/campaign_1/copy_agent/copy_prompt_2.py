from pydantic import BaseModel, Field

# Prompt template
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   ex: csv_column_prefix = "email4" will prefix all CSV columns with "copy_email4_*"
#   when generating multiple emails in a sequence. Example values: "email1", "email2", "email3", "email4"
#   If not provided, standard column names will be used (like copy_response_subject)
# - Required "prompt_template" variable
# - Required "StructuredEmail" pydantic model

prompt_template = """# Goal
Write a personalized cold email to {{ person_first_name }} {{ person_last_name }}, {{ job_title }} at {{ company_name }}, based on the research results below. This should be a highly effective cold outreach email that will get a response.

# Target
- Name: {{ person_first_name }} {{ person_last_name }}
- Job Title: {{ job_title }}
- Company: {{ company_name }}

# Sender Information  
- Sender Name: Trent Ballard
- Sender Company: SalesEQ
- Sender Position: Co-Founder & CTO

# About SalesEQ
- SalesEQ is a sales intelligence platform that transforms unstructured sales call data into detailed insights
- Key features include vocal inflection analysis, emotional intelligence metrics, and question type tracking
- SalesEQ analyzes both audio and video data, not just transcripts
- Customers like Kayesa and Gartner have seen improved speech delivery, BANT adherence, and close rates

# Research Results
{{ research_content }}

# Reddit thread
Thread title: What's your top performing cold email?
## Discussion
When I was an SDR I spent hours researching everything there is to know about emailing. Which subject lines perform best, what time do emails get opened, how many characters should it have, etc. I wrote the perfect cadence and automated it so I never had to think about it again. I would drop 100-500 new prospects into it a week and would book 6-7 meetings per week.

Here are some of the things I found in my research:
- 58% of adults check their email first thing in the morning (Try sending your emails between 7-9:30))
- 2.7 seconds is how long people take to decide if they are going to read your email or delete it - get to the point quickly
- 80% of people only scan your email - write short sentences with bold words and use lots of white space
- Emails written at a 3rd grade reading level perform the best - don't use big words and jargon to sound cool, it lowers the readability

The perfect email should:
- Be less than 90 words
- Use 1 to 2 sentence paragraphs so it can be scanned
- Never incude ANY links or attachments
- Write like you talk
- Imagine the reader is a high schooler - use simple language
- Avoid email clichés
- Only ask 1 question

## Email
It's a feature specific email. I choose a cool feature about my company, one that I know is interesting, and share a case study. Most reps make the mistake of trying to talk about every single feature and benefit their company has in every single email.
You should never find yourself writing "we offer this, and this, and this, AND this, with a side of this and we help brands like Brand, Brand, and Brand!" -- its info overload! Focus and be specific!

### Email Structure

Hey [first name] - I'm not sure if you've ever looked into [cool thing your company does] but I thought you might find our [feature] interesting.

We worked with relevant client to do the [cool thing] and they saw a [impressive result].

Just wanted to send you a message and see if [company] might be interested in checking this out.

If so, let me know and we can set up a quick call!


### Example Email

Hey cat owner - I'm not sure if you've looked into using a tool to remove cat hair but I thought you might find the furminator interesting.

I recently worked with a dog owner who used our furminator to eliminate 30% of his dog's excess hair which saved him tons of time on vacuuming.

Just wanted to send you a message to see if you might be interested ini checking this out.

If so let me know and we can set up a quick call!

# Role
You are a world-class B2B SaaS cold email copywriter who specializes in creating high-converting, personalized outreach emails for sales teams.

# Output Format 
```json
{
  "greeting": "Hey [first_name]",
  "intro": {
    "hook": "I'm not sure if you've ever looked into [cool_feature] at [company], but I thought you might find this interesting."
  },
  "body": {
    "case_study": "We worked with [client_name] to implement [cool_feature] and they saw [impressive_result]."
  },
  "call_to_action": {
    "inquiry": "Just wanted to see if [recipient_company] might be interested in checking this out.",
    "next_step": "If so, let me know and we can set up a quick call."
  },
  "notes": {
    "tone": "Casual, friendly, and concise",
    "style": "Less than 90 words total, 2-sentence paragraphs, single link or attachment, simple language (3rd grade reading level), and one clear question"
  }
}
```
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
    greeting: str = Field(..., description="The greeting, including the recipient's first name")
    intro: EmailIntro
    body: EmailBody
    call_to_action: EmailCallToAction
    notes: EmailNotes 