# Prompt template
# - Must have a "prompt template" varible

# Wrap varibles names (columns in your csv) in double curly braces

prompt_template = """# Goal
Generate a research report on {{ person_first_name }} {{ person_last_name }} at {{ company_name }}. Focus on generator largest amount of unique information (entropy) on {{ person_first_name }} {{ person_last_name }} and {{ company_name }} you can find. This research will be used for a cold email campaign.

# Outreach Details
Outreaching company (my company): SalesEQ
Outreaching Company details:
- Founders are Danny Engels & Trent Ballard
- SalesEQ is a sales intelligence platform
- SalesEQ takes unstructured sales call data & transforms it to detailed structured data such as:
    - Vocal inflection (upwards, downwards, neutral report)
    - Emotional Intelligence Analysis (Empathy, Confidence, Relationship building)
    - Question types (Open/Closed, Level 1-3)
- Models based on video/audio files, not just transcripts (this shows its ability to understand the nuances of the conversation better than competitors)
- In our early testing, reps from Kayesa & Gartner have seen drastic improvements in there speech deliverability, BANT adherence, & close-rates

Outreaching Person (Me): Trent Ballard
Outreaching Person details:
- 25 years old
- Lives in Miami Florida for last 6 months
- From Washington DC/Northern Virginia area (spent first 25 years of life in this area)
- Went to University of Virginia and eaned B.S. Computer Science in Spring 2022, and M.S. in Computer Science in Fall 2022
- Backend Engineer at Capital One (ex-Capital One) (Feb 2023 - October 2024)

# Candidate Details
- Name: {{ person_first_name }} {{ person_last_name }}
- Job Title: {{ job_title }}
- Company: {{ company_name }}
- Location: {{ person_city_state }}
- Industry: {{ company_industry }}
- Company Size: {{ company_num_employees }} employees
- Apollo Company Tags: {{ company_tags_1 }}
- LinkedIn Profile: {{ person_linkedin }}

# Research Goals:
1. {{ person_first_name }} {{ person_last_name }} at {{ company_name }} Person-Specific Insights: Find important insights about {{ person_first_name }} {{ person_last_name }} that would help in outreach with my company SalesEQ
examples:
- Works with a specific type of business (e.g. MSPs, SaaS, etc.)
- Previous companies they have worked for
- conicidences they share with Trent and SalesEQ

2. Industry & Market Trends: Identify current trends and challenges in the {{ company_industry }} space
examples:
- New ground breaking market shifts
- New regulations
- New products
- New services
- New competitors
- New opportunities
- New challenges

3.Company-Specific Insights: Look for recent news, press releases, or articles related to {{ company_name }} that might indicate challenges, milestones, or strategic initiatives that could relate to their sales efforts.
examples:
- Recent news
- Recent press releases
- Recent articles
- Recent events
- Recent challenges
- Recent opportunities

4. Pain Points & Opportunities: Find common pain points for {{ company_name }}, such as difficulties in closing sales or managing sales call data, which could be addressed by a platform like SalesEQ.
examples:
- Difficulties in closing sales
- Difficulties in managing sales call data
- Difficulties in managing sales data
- Difficulties in managing sales processes
- Difficulties in managing sales teams

5. Communication Style & Terminology: Determine the common language and key performance indicators (e.g., speech deliverability, emotional intelligence, BANT adherence) relevant in this industry and role that can be leveraged in a tailored email message.
examples:
- Common language
- Key performance indicators
- Communication style
- Terminology

# Other Important Notes:
- Focus on generating largest amount of unique information on this person and company you can find.
- ALWAYS search the persons linkedin profile rigorously, the linkedin profile url is above.
- Always do a search on the companys website rigorously
- DO NOT include any "Future Research" or "Addtional Steps" in your output
- DO NOT include any "Example emails" or "Example of Tailored Email" in your output, this will be done later by a different agent

# Important links:
- {{ company_link_1 }}
- {{ company_link_2 }}
- {{ company_link_3 }}
- {{ company_link_4 }}

# Role
You are an expert research assistant and expert in cold email outreach for a B2B SaaS startup.

# Output Requirements:
- Provide structured data and key insights from the search results, including URLs or citations where appropriate.
- Highlight any specific details that can be directly referenced in the email to demonstrate personalization and understanding of {{ company_name }}'s business context.
- Summarize findings in bullet points or a short report format to facilitate easy integration into the email draft.
"""
