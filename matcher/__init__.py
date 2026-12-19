"""
The `matcher` package holds the app's "brains", kept separate from Flask:
  resume_parser   - PDF -> text
  skill_extractor - text -> list of skills
  job_matcher     - skills -> ranked jobs
  email_generator - job + user -> email subject/body
"""
