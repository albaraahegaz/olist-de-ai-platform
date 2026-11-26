# DEPI Graduation Project — Agent Instructions

## 1. Project Overview

Build a professional Data Engineering and AI platform using the Olist Brazilian E-Commerce dataset.

The platform must provide:
- A reliable, repeatable data pipeline.
- An Azure Lake Database foundation.
- A Snowflake analytics warehouse.
- A dbt transformation layer.
- A custom web application.
- AI-powered analytics and review intelligence.
- Monitoring, security, and cost controls.

Follow the agreed architecture and project documentation in the repository.

## 2. Approved Technology Stack

Use the following technologies:

- Azure Data Lake Storage Gen2
- Azure Synapse Analytics
- PySpark
- Python
- Snowflake
- dbt Core with dbt-snowflake
- FastAPI
- Next.js
- GitHub and GitHub Actions

Do not introduce AWS, Google Cloud, Databricks, or alternative platforms without explicit approval.

## 3. Agreed Architecture

Follow this data flow:

Olist CSV Dataset
→ ADLS Gen2 Bronze
→ Azure Synapse Spark / PySpark
→ ADLS Gen2 Silver
→ Snowflake Storage Integration and External Stage
→ Snowflake Staging
→ dbt transformations
→ Snowflake Gold

Project 24 requirement:
- Spark must create or register a Lake Database table.
- The same table must be visible and queryable through Synapse Serverless SQL using shared metadata.

Application flow:

Snowflake Gold
→ FastAPI
→ Next.js Frontend

AI features:
- Natural-language analytics assistant using approved, parameterized, read-only queries.
- Review sentiment and theme analysis, with structured results stored in Snowflake.

## 4. Important Engineering Rules

- Build incrementally. Do not attempt the entire project in one task.
- Prefer modular, maintainable, reusable code.
- Use clear naming conventions and documentation.
- Validate data types, nulls, duplicates, relationships, and expected row counts.
- Write tests for important transformations and application functionality.
- Never expose credentials, API keys, passwords, or tokens.
- Never commit real environment files or datasets.
- Use environment variables and safe example configuration files.
- Never connect the frontend directly to Snowflake.
- Never allow unrestricted AI-generated SQL execution.
- Use read-only database permissions for application queries.
- Do not introduce unnecessary infrastructure or paid services.

## 5. Cost and Infrastructure Lifecycle

The project must support two operating modes:

### Active Mode
All required services operate normally.

### Preservation Mode
- Stop or suspend unnecessary billable compute.
- Preserve databases, tables, storage, configuration, and infrastructure.
- Avoid deleting resources as a shutdown method.
- Provide documented shutdown and reactivation procedures.
- Provide scripts to automate safe shutdown, reactivation, and health checks.

## 6. Development Workflow

- Keep the main branch stable.
- Use feature branches for separate tasks.
- Review changes before merging.
- Avoid simultaneous edits to the same files.
- Do not make architectural changes without approval.
- Do not overwrite existing work without checking it first.

## 7. Agent Behavior

Before implementing a task:
1. Inspect the relevant files.
2. Understand the existing architecture.
3. Identify dependencies.
4. Explain the planned changes for complex tasks.

After implementation:
1. Run relevant tests.
2. Report files created or modified.
3. Report test results.
4. Identify unresolved issues.
5. Document important decisions.

Do not invent successful test results or claim that cloud resources were deployed without verification.

## 8. Cloud Safety

Cloud resource creation, modification, deletion, and deployment require explicit approval.

Before executing potentially expensive or destructive cloud operations:
- Explain what the operation does.
- Identify possible costs.
- Identify possible data loss.
- Wait for approval.

Never delete project resources or data without explicit authorization.

## 9. Source of Truth

The approved architecture and subsequent explicit decisions from the project owner take priority.

If older reference documents conflict with the final agreed architecture, follow the final architecture and document the discrepancy.

Do not silently change technologies, architecture, requirements, or project scope.