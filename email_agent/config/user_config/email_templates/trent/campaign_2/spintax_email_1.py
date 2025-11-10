# Spintax template
# - Required: email_spintax variable - The spintax for the email
# - Optional: csv_column_prefix - Used to prefix column names in the output CSV to avoid conflicts
#   when generating multiple research results for different purposes.
#   Example values: "email1", "email2", etc.
#   If not provided, columns will use format "writer__field_name" (with double underscore)

# spintax options
# Smartlead Built-in Spintax Options:
# sl_time_of_day
# sl_time_of_day_cap
# sl_time_of_week

csv_column_prefix = "email1" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

email_spintax = """subject: {{copy_email1_response_subject}}

{good day {{person_first_name}}, | hi {{person_first_name}}, happy {{sl_day_of_week}}! | happy {{sl_day_of_week}}, {{person_first_name}}! | hello {{person_first_name}}, happy {{sl_day_of_week}} | hey {{person_first_name}}, | hi {{person_first_name}}, | hey {{person_first_name}} | good {{sl_time_of_day}} {{person_first_name}},}

{{copy_email1_response_personalized_hook}}

{{copy_email1_response_case_study}}

{{copy_email1_response_call_to_action}}

Trent Ballard
Founder @ SalesEQ
"""
