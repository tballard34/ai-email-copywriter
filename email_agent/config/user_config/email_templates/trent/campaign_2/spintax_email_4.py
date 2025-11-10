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

csv_column_prefix = "email4" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

email_spintax = """subject: RE: {How|The Way|Discover How|See How} SalesBlaster {Cut|Reduced|Slashed|Shrank|Eliminated} {Ramp Time|Rep Onboarding Time|Sales Rep Ramp Time|Rep Training Time} and {Boosted|Increased|Improved|Lifted|Skyrocketed} {Close Rates|Win Rates|Conversion Rates|Deal Success Rates} with SalesEQ

{{copy_email4_response_greeting_line_personalized}}

{{copy_email4_response_acknowledgement_and_breakup_line_personalized}}

{{copy_email4_response_personalized_complement_or_wish}}

{{copy_email4_response_soft_call_to_action_if_interested}}

{{copy_email4_response_open_door_exit_personalized}}

Trent Ballard
Founder @ SalesEQ
"""