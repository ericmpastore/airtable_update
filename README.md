# airtable_update
This project uses Python, Git, and Claude Code to build a system to generate a social media plan for the month in CSV format. A script then pushes the social media plan to Airtable where a social media manager can develop the assets and post to each platform.

In this initial version, the push_to_airtable.py script reads the social media plan from a CSV file, reads the API key for Airtable from a TXT file, and then uses the Airtable API to push the records to Airtable. The CSV is generated from Claude Code using a prompt.

Future versions will run the entire script as soon as the new CSV is created.

EPastore, 05/10/2026





