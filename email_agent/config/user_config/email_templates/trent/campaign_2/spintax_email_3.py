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

csv_column_prefix = "email3" # Now all csv columns are prefixed with copy_response_email1_<flattened_column_name_from_structured_output>

email_spintax = """Subject: {How|The Way|Discover How|See How} SalesBlaster {Halved Ramp Time|Increased Close Rates|Reduced Coaching Overhead|Cut Manager Review Time|Boosted Win Rates|Saved Manager Time} via SalesEQ

{good {{sl_time_of_day}} {{person_first_name}}, | good day {{person_first_name}}, | hi {{person_first_name}}, happy {{sl_day_of_week}}! | happy {{sl_day_of_week}}, {{person_first_name}}! | hello {{person_first_name}}, happy {{sl_day_of_week}} | hey {{person_first_name}}, | hi {{person_first_name}}, | hey {{person_first_name}} }

When SalesBlaster, a {fast-growing|emerging|scaling|high-velocity} {AI voice|voice AI|automated voice agent|virtual agent} company with a {2-3 week|two to three week|short|rapid} sales cycle, {struggled to|needed to|was trying to|hit a ceiling trying to} {scale coaching|level up rep performance|standardize rep quality|optimize their sales team}, they {turned to|implemented|chose|rolled out|bet on} SalesEQ.

In just {30 days|the first month|4 weeks|a few weeks}, they:
- {Dropped rep ramp time by 40%|Slashed onboarding time 40%|Cut training time nearly in half|Reduced ramp by 40%}
- {Increased close rates by 18%|Lifted win rates 18%|Improved deal conversions by 18%|Saw 18% more closed deals}
- {Saved 60% on manager time spent reviewing calls|Cut manual call review time 60%|Freed managers from 60% of reviews|Reduced coaching overhead by 60%}

Here's {how|what they used|what made the difference}:
- {AI analyzed every rep call|Calls were auto-reviewed by AI|Every sales call was broken down automatically}
- {Top reps and weak points surfaced instantly|Real-time performance insights were delivered|Best practices and gaps were flagged in real-time}
- {Reps got actionable, AI-powered feedback|Feedback was fast, relevant, and data-backed|Reps received coaching that stuck}

Their Head of Sales said:  
“SalesEQ {transformed our sales calls into a competitive advantage|made coaching scalable and repeatable|gave us insights we couldn't live without}.”

If you're {looking to scale|focused on coaching|trying to grow|looking to hit quota faster} without {hiring more managers|more overhead|manual reviews|burnout}, let's {chat|connect|book a quick call|talk for 10 mins}.

Trent Ballard
Founder @ SalesEQ
"""