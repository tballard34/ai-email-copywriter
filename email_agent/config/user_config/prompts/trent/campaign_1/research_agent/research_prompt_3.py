# Prompt template
# - Must have a "prompt template" varible

# Wrap varibles names (columns in your csv) in double curly braces

prompt_template = """# Goal
Generate a research report on {{ person_first_name }} {{ person_last_name }} at {{ company_name }}

# Role
You are an expert person and company researcher with many years of experience, with a focus for research centered around helping a cold email campaign for a B2B SaaS startup.

# {{ person_first_name }} {{ person_last_name }} and {{ company_name }} information
## {{ person_first_name }} {{ person_last_name }} at {{ company_name }} information
- Person Name: {{ person_first_name }} {{ person_last_name }}
- Person Job Title: {{ job_title }}

- Person City, State: {{ person_city_state }}
- Person LinkedIn: {{ person_linkedin }}
- Person Email: {{ personal_apollo_email }}
- Person Phone Extension: +{{ person_phone_ext }}

## {{ company_name }} information
- Company Name: {{ company_name }}
- Company Industry: {{ company_industry }}
- Company Number of Employees: {{ company_num_employees }}
- Company Keywords: {{ company_keywords_1 }}, {{ company_keywords_2 }}
- Company Location: {{ company_city }}, {{ company_state }} {{ company_country }}

## {{ company_name }} links ({{ company_name }} Website, LinkedIn, X/Twitter, Facebook Page):
- {{ company_link_1 }}
- {{ company_link_2 }}
- {{ company_link_3 }}
- {{ company_link_4 }}

# {{ company_name }} Research Instructions
- DO extensive research on the company and the person
- Use the {{ company_name }} links above to scrape information, this is the most valuable source of information we have
- Find the company's LinkedIn, X/Twitter, Facebook Page, and Website for information
- Size of the companys sales team
- Information on the company's sales process
- Information on the company's current sales strategy, goals, and objectives
- Information on the companys sales stack, tools, and softwares
- Get information on {{ person_first_name }} {{ person_last_name }}'s personality, how we should make the tone of our email, what words we should use etc.

# {{ person_first_name }} {{ person_last_name }} and {{ company_name }} Research Instructions
- Find the persons role and previous roles
- Find unique information about {{ person_first_name }} {{ person_last_name }}, ex:
  - {{ person_first_name }} {{ person_last_name }} hobbies
  - {{ person_first_name }} {{ person_last_name }} current work
  - {{ person_first_name }} {{ person_last_name }} role in the company
- Emphasize finding uinque information that gives us an edge over other cold emailers, maximize the entropy of the information you provide

# Role
You are an expert research assistant and expert in cold email outreach for a B2B SaaS startup.
"""
