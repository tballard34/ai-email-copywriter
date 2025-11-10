# class EmailObservation(BaseModel):
#     observation: str = Field(..., description="An observation about the person or company you are emailing")

# class EmailProblemChallenge(BaseModel):
#     problem_challenge: str = Field(..., description="A problem/challenge that the person or company you are emailing is facing")

# class EmailSolution(BaseModel):
#     solution: str = Field(..., description="How SalesEQ solves the problem/challenge")

# class EmailCallToAction(BaseModel):
#     call_to_action: str = Field(..., description="A call to action to get the recipient to take action")

# class EmailNotes(BaseModel):
#     tone: str = Field(..., description="The tone of the email")
#     style: str = Field(..., description="The style guidelines for the email")


# class StructuredEmail(BaseModel):
#     subject: str = Field(..., description="The subject line of the email")
#     greeting: str = Field(..., description="The greeting, including the recipient's first name")
#     intro: EmailObservation
#     body: EmailProblemChallenge
#     solution: EmailSolution
#     cta: EmailCallToAction
#     notes: EmailNotes 

email_spintax = """{{copy_email1_response_greeting}}

{{copy_email1_response_problem_statement}}

{{copy_email1_response_solution_deep_dive}}

{{copy_email1_response_founder_credentials}}

{{copy_email1_response_concrete_traction}}

{{copy_email1_response_market_opportunity}}

{{copy_email1_response_call_to_action}}

{{copy_email1_response_signature}}
"""