# AI Email Copywriter

A repo to write custom, personalized emails using AI.

## Features

1. Custom research on each targeted lead/person
2. Completely data-driven pipeline (input CSV with leads, config with desired sequence, prompts for research & copywriting control, LLM templating and spintax to generate emails)
3. Can write up to 2k emails per hour (bottleneck is LLM API rate limiting)


## Results

1. Used to write over 30k emails
2. Up to 7% respond rates received on campaigns


## Implmentation

Every email is curated using three primary AI agents.

Research agent -> Copywriter agent -> Spintax agent

### Research Agent

The research agent scans the web and does personalized research for a targeted person based on any available public info. It can scrape LinkedIn, Facebook, blogs to find any relevant information as to how we should tailor the email to this person

### Copywriter Agent

The copywriter agent takes the output of the research agent and writes a tailored email given the requirements set forth by the user via a prompt

### Spintax Agent

The spintax agent pulls together the final email sequence to send

## Example

Check `pipeline_output/archive/cam-2/pipeline_20250420_130936` for an example pipeline run