# VUKA Backend

## Overview

VUKA is a web app that transforms casual social media screen time into structured pathways for career advancement for high school graduates in Kenya. Beyond engaging users with progressive skill assessments, the platform matches user profiles with high-value educational content creators on social media and provides automated career guidance pipelines.

This repository contains the **backend API** for VUKA, built with **FastAPI**. It handles user authentication and multi-device synchronization, onboarding and progressive assessment mapping, automated content discovery via external APIs, AI-assisted verification grading, and opportunity routing.

## Key Features

- **User management** Registration and authentication using an email and password workflow, featuring stateless session tracking to synchronize user states across multiple devices .
- **Content pathways** The system runs site-restricted keyword queries to fetch clean tutorial metadata and deep-links users directly to trusted educational assets on TikTok and YouTube.
- **Verified assessments** Forces users to clear a dynamic check-in quiz or text code sandbox when they return from their social media lesson before unlocking points.
- **User progress tracking** Records key milestone metrics like total experience points (XP) and consecutive day counters to update user progress states automatically.
- **Opportunity recommendations** The system tracks cumulative user points; crossing a 500 XP threshold unlocks active regional scholarships and tech bootcamp opportunities.

## Data Model

The database design is documented in full in the project's [ERD documentation](#) (see `docs/`) At a high level, the schema consists of six core tables:

| Table | Purpose |
|---|---|
| `registration` | Stores basic contact information, names, and encrypted password strings for unique user accounts. |
| `onboarding-assessment` | Stores a user's initial career vector interests, baseline skill tiers, and preferred social platforms. |
| `content_pathway` | Recommends content on social media platforms personalized to the graduate’s interests. |
| `verified_assessments` | Manages post-mission homework checkpoints, storing dynamic quiz data and submission statuses. |
| `user_progress` | Handles the internal scoring engine, tracking lifetime experience points and consecutive daily streaks. |
| `opportunity_recommendation` | Manages the outbound career bridge pipeline and caches external open-web scholarship search data. |

### Entity Relationships

- One **registration account** &rarr; one **onboarding-assessment** (1:1) 
- One **onboarding-assessment** &rarr; many **content_pathway** records (1:N) 
- One **registration account** &rarr; many **verified_assessments** logs (1:N) 
- One **content_pathway asset** &rarr; many **verified_assessments** logs (1:N) 
- One **registration account** &rarr; many **user_progress** status lines (1:N) 
- One **registration account** &rarr; many **opportunity_recommendation** applications (1:N) 

## Tech Stack

- **Framework:** FastAPI (Python) 
- **Database:** Relational (SQL) — see data model above 
- **AI/ML:** Gemini 2.5 Flash for dynamic quiz generation and profile vectorization 
- **External services:** YouTube Data API v3 for tutorial discovery, Google Serper API for automated TikTok crawls and scholarship scraping 

## Prerequisites

- Python 3.10+
- A running instance of your chosen SQL database (e.g., PostgreSQL) 
- API credentials for Google Serper and Google Gemini
- `pip` for dependency management

## Installation

```bash
git clone git@github.com:akirachix/Vuka_Backend.git
cd Vuka_Backend

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

## Running the App

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`, with interactive documentation at `http://localhost:8000/docs`.

## Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | Connection string for the SQL database  |
| `SERPER_API_KEY` | API key used for the Google Serper search gateway  |
| `GEMINI_API_KEY` | API key used for the Google Gemini inference model |
| `SECRET_KEY` | Secret key used for hashing/signing (e.g., JWT)  |

## Project Structure

```text
app/
├── main.py            # FastAPI app entrypoint
├── models/            # Database models
├── schemas/           # Pydantic schemas for request/response validation
├── routers/           # API route definitions
├── services/          # Business logic (Serper search scripts, Gemini tokenizers, streak calculators)
└── core/              # Config, security, database session management
```

## API Documentation

Once running, FastAPI automatically generates interactive API docs:

- Swagger UI: `/docs`
- ReDoc: `/redoc`

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes with clear messages
4. Open a pull request describing the changes

