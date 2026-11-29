# AI-Powered Multi-Platform Prospect Discovery API

A FastAPI-based application that discovers relevant prospects across multiple online platforms based on natural-language search queries using LLM-powered query understanding.

## Features

- **REST API Endpoint**: `POST /prospect-discovery` for natural language prospect search
- **LLM-Powered Query Understanding**: Extracts structured search parameters (interest, audience, location) from natural language
- **Multi-Platform Discovery**: 9 platforms integrated (Google, LinkedIn, X/Twitter, YouTube, Instagram, Facebook, Threads, WhatsApp, Email)
- **Profile Consolidation**: Identifies and merges duplicate profiles across platforms using fuzzy matching
- **Contact Information Extraction**: Discovers publicly available emails, phone numbers, and WhatsApp links
- **Relevance Scoring**: LLM-based relevance classification for discovered prospects
- **Error Resilience**: Failed platforms don't block others
- **Structured JSON Output**: Consistent response format with verified profile links
- **Environment-based Configuration**: Secure credential management via `.env` file
- **Backward Compatibility**: Includes original `POST /posting` endpoint for multi-platform posting

## Supported Discovery Platforms

| Platform | Discovery Method | Profile Types |
|----------|------------------|---------------|
| Google | Custom Search API / SerpAPI | Public profiles, websites, contact pages |
| LinkedIn | Google site: search / SerpAPI | Professional profiles |
| X/Twitter | Twitter API v2 / Google site: search | Public user profiles, tweets |
| YouTube | YouTube Data API v3 / Google site: search | Creator/channel profiles |
| Instagram | Google site: search / SerpAPI | Public profiles |
| Facebook | Google site: search / SerpAPI | Public profiles and pages |
| Threads | Google site: search / SerpAPI | Public profiles |
| WhatsApp | Google site: search (wa.me links) | Public contact links |
| Email | Google site: search (email patterns) | Public email addresses |

## Project Structure

```
ai-prospect-discovery/
├── app/
│   ├── main.py                      # FastAPI app & endpoints
│   ├── schemas.py                   # Pydantic models (Posting + Discovery)
│   ├── config.py                    # Environment configuration
│   ├── platforms/
│   │   ├── base.py                  # Abstract base class for posting
│   │   ├── search_base.py           # Abstract base class for search
│   │   ├── twitter.py               # Twitter/X posting
│   │   ├── linkedin.py              # LinkedIn posting
│   │   ├── facebook.py              # Facebook posting
│   │   ├── reddit.py                # Reddit posting
│   │   ├── telegram.py              # Telegram posting
│   │   ├── discord.py               # Discord posting
│   │   ├── mastodon.py              # Mastodon posting
│   │   ├── bluesky.py               # Bluesky posting
│   │   ├── google_search.py         # Google search discovery
│   │   ├── linkedin_search.py       # LinkedIn search discovery
│   │   ├── x_search.py              # X/Twitter search discovery
│   │   ├── youtube_search.py        # YouTube search discovery
│   │   ├── instagram_search.py      # Instagram search discovery
│   │   ├── facebook_search.py       # Facebook search discovery
│   │   ├── whatsapp_search.py       # WhatsApp link discovery
│   │   ├── threads_search.py        # Threads search discovery
│   │   └── email_search.py          # Email discovery
│   └── services/
│       ├── posting_service.py       # Posting orchestration
│       ├── llm_service.py           # LLM integration (Gemini/OpenAI/Anthropic)
│       ├── query_service.py         # Natural language query understanding
│       ├── search_service.py        # Multi-platform search orchestration
│       ├── profile_extractor.py     # Profile data extraction & validation
│       ├── deduplication_service.py # Duplicate profile consolidation
│       ├── relevance_service.py     # Prospect relevance scoring
│       └── prospect_service.py      # Main discovery orchestrator
├── tests/
│   ├── test_posting.py              # Posting system tests
│   └── test_prospect_discovery.py   # Discovery system tests
├── .env.example                     # Environment template
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## Setup Instructions

### Prerequisites

- Python 3.10+
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd ai-prospect-discovery
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API credentials
   ```

5. **Run the server**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 4000
   ```

6. **Access API Documentation**
   - Swagger UI: http://localhost:4000/docs
   - ReDoc: http://localhost:4000/redoc

## API Usage

### Prospect Discovery Endpoint

```http
POST http://localhost:4000/prospect-discovery
```

### Request Body

```json
{
  "query": "Football lovers in Washington DC in USA"
}
```

### Input Requirements

- Natural language query describing target audience, interest, and location
- Maximum 500 characters

### Response Format

```json
{
  "success": true,
  "query": "Football lovers in Washington DC in USA",
  "total_prospects": 2,
  "prospects": [
    {
      "name": "John Smith",
      "location": "Washington DC, USA",
      "social_link": [
        {
          "platform": "LinkedIn",
          "link": "https://linkedin.com/in/johnsmith"
        },
        {
          "platform": "X",
          "link": "https://x.com/johnsmith"
        },
        {
          "platform": "Email",
          "link": "mailto:john@example.com"
        },
        {
          "platform": "WhatsApp",
          "link": "https://wa.me/15551234567"
        }
      ]
    }
  ]
}
```

### Example cURL Request

```bash
curl -X POST http://localhost:4000/prospect-discovery \
  -H "Content-Type: application/json" \
  -d '{"query": "Football lovers in Washington DC in USA"}'
```

### Test Queries (from assignment)

1. `Football lovers in Washington DC in USA`
2. `Digital marketing agency owners in New York USA`
3. `Startup founders in London UK`
4. `Cricket lovers in Ahmedabad India`
5. `Restaurant owners in Dubai UAE`

### Posting Endpoint (Legacy)

```http
POST http://localhost:4000/posting
```

See original documentation below for posting API details.

## LLM Platform Comparison & Recommendation

### A. LLM Platform Comparison

| Criteria | Google Gemini | OpenAI | Anthropic Claude |
|----------|---------------|--------|------------------|
| **Provider** | Google | OpenAI | Anthropic |
| **Recommended Model** | gemini-1.5-flash | gpt-4o-mini | claude-3-haiku |
| **Input Cost (per 1M tokens)** | $0.075 | $0.15 | $0.25 |
| **Output Cost (per 1M tokens)** | $0.30 | $0.60 | $1.25 |
| **Response Speed** | Very Fast (~1-2s) | Fast (~2-3s) | Fast (~2-3s) |
| **Query Understanding Accuracy** | Excellent | Excellent | Excellent |
| **Context Window** | 1M tokens | 128K tokens | 200K tokens |
| **JSON Mode Support** | ✅ Native | ✅ Native | ✅ Native |
| **Free Tier** | Generous | Limited | Limited |

### B. Best Model Selection

**Recommended: Google Gemini 1.5 Flash**

**Reasoning:**
1. **Best Cost/Performance Ratio**: 50% cheaper than GPT-4o-mini with comparable accuracy
2. **Speed**: Fastest response times among the three providers
3. **Context Window**: 1M tokens allows processing large search result sets
4. **JSON Output**: Native structured output support reduces parsing errors
5. **Free Tier**: Generous free tier for development and testing

### C. Cost Optimization Strategies

1. **Prompt Optimization**: Use concise, structured prompts with few-shot examples
2. **Model Selection**: Use Gemini 1.5 Flash for query understanding; reserve Pro models for complex relevance classification
3. **Caching**: Cache query understanding results for identical/similar queries
4. **Batch Processing**: Process multiple profiles in single relevance classification calls
5. **Deterministic Validation**: Use regex/validation for emails, phones, URLs instead of LLM calls
6. **Token Limits**: Set max_tokens to prevent runaway costs

### D. Final LLM Recommendation

| Parameter | Value |
|-----------|-------|
| **Recommended Provider** | Google Gemini |
| **Recommended Model** | gemini-1.5-flash |
| **Fallback Model** | gemini-1.5-pro / gpt-4o-mini |
| **Estimated Input Tokens/Request** | ~2,000 (query + search results) |
| **Estimated Output Tokens/Request** | ~500 (structured JSON) |
| **Estimated Cost/Request** | ~$0.0003 (using Flash) |
| **Expected Response Time** | 1-3 seconds |
| **Reason for Selection** | Optimal balance of accuracy, speed, and cost for structured JSON tasks |

**Alternative for Higher Accuracy**: Gemini 1.5 Pro ($0.0015/request) or GPT-4o-mini ($0.0005/request)

## Platform Configuration

### Required for Prospect Discovery

| Platform | API/Credentials | Setup Guide |
|----------|-----------------|-------------|
| **LLM (Required)** | Gemini API Key | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **Google Search** | Custom Search API Key + CX | [Programmable Search](https://programmablesearchengine.google.com/) |
| **SerpAPI (Alternative)** | SerpAPI Key | [SerpAPI](https://serpapi.com/) |
| **YouTube** | YouTube Data API v3 Key | [Google Cloud Console](https://console.cloud.google.com/apis/library/youtube.googleapis.com) |
| **X/Twitter** | Bearer Token | [Twitter Developer](https://developer.twitter.com/) |

### Required for Posting (Legacy)

See original platform configuration section below.

## Running Tests

```bash
# Run all tests
pytest

# Run prospect discovery tests only
pytest tests/test_prospect_discovery.py -v

# Run posting tests only
pytest tests/test_posting.py -v

# Run with coverage
pytest --cov=app tests/
```

## Sample API Requests & Responses

### Prospect Discovery - Successful Request

**Request:**
```bash
curl -X POST http://localhost:4000/prospect-discovery \
  -H "Content-Type: application/json" \
  -d '{"query": "Football lovers in Washington DC in USA"}'
```

**Response:**
```json
{
  "success": true,
  "query": "Football lovers in Washington DC in USA",
  "total_prospects": 2,
  "prospects": [
    {
      "name": "John Smith",
      "location": "Washington DC, USA",
      "social_link": [
        {"platform": "LinkedIn", "link": "https://linkedin.com/in/johnsmith"},
        {"platform": "X", "link": "https://x.com/johnsmith"},
        {"platform": "Email", "link": "mailto:john@example.com"}
      ]
    },
    {
      "name": "Sarah Johnson",
      "location": "Washington DC, USA",
      "social_link": [
        {"platform": "Instagram", "link": "https://instagram.com/sarahj"},
        {"platform": "YouTube", "link": "https://youtube.com/@sarahj"}
      ]
    }
  ]
}
```

### Validation Error Response

**Request:**
```bash
curl -X POST http://localhost:4000/prospect-discovery \
  -H "Content-Type: application/json" \
  -d '{"query": ""}'
```

**Response:** (HTTP 422)
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "query"],
      "msg": "String should have at least 1 character",
      "input": ""
    }
  ]
}
```

## Original Posting System Documentation

### Posting Endpoint

```http
POST http://localhost:4000/posting
```

### Request Body

```json
{
  "message": "Check out our latest business platform and grow your online visibility. https://example.com"
}
```

### Validation Rules

- Message must not exceed 200 characters
- Must contain exactly one CTA link (URL)
- URL must be valid (http/https)

### Response Format

```json
{
  "success": true,
  "results": [
    {
      "platform": "Twitter/X",
      "status": "success",
      "posted_url": "https://twitter.com/user/status/123",
      "public_access": true,
      "date": "2026-11-15",
      "time": "10:30:00",
      "error": null
    }
  ]
}
```

### Example cURL Request

```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "Check out our platform! https://example.com"}'
```

## Platform Configuration (Posting)

### Twitter/X
1. Apply for developer access at https://developer.twitter.com/
2. Create a project and app
3. Generate Bearer Token (OAuth 2.0) or API Keys (OAuth 1.0a)

### LinkedIn
1. Create app at https://developer.linkedin.com/
2. Request `w_member_social` scope
3. Generate access token via OAuth 2.0

### Facebook
1. Create app at https://developers.facebook.com/
2. Add Facebook Login and Pages products
3. Generate Page Access Token with `pages_manage_posts` permission

### Reddit
1. Create app at https://www.reddit.com/prefs/apps (type: script)
2. Note client_id and client_secret
3. Use username/password for OAuth flow

### Telegram
1. Message @BotFather on Telegram
2. Create new bot with `/newbot`
3. Get chat ID by messaging bot and visiting `https://api.telegram.org/bot<TOKEN>/getUpdates`

### Discord
1. Server Settings → Integrations → Webhooks
2. Create webhook and copy URL

### Mastodon
1. Go to Preferences → Development → New Application
2. Select `write:statuses` scope
3. Copy access token

### Bluesky
1. Go to https://bsky.app/settings/app-passwords
2. Create app password
3. Use handle and app password


## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=app tests/
```

## Sample API Requests & Responses

### Successful Request

**Request:**
```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "Launching our new product! Check it out: https://myapp.com"}'
```

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "platform": "Twitter/X",
      "status": "success",
      "posted_url": "https://twitter.com/user/status/1857423891234567890",
      "public_access": true,
      "date": "2026-11-15",
      "time": "14:32:15",
      "error": null
    },
    {
      "platform": "LinkedIn",
      "status": "success",
      "posted_url": "https://www.linkedin.com/feed/update/urn:li:activity:7263849213456789504",
      "public_access": true,
      "date": "2026-11-15",
      "time": "14:32:16",
      "error": null
    },
    {
      "platform": "Facebook",
      "status": "success",
      "posted_url": "https://www.facebook.com/123456789/posts/987654321",
      "public_access": true,
      "date": "2026-11-15",
      "time": "14:32:17",
      "error": null
    },
    {
      "platform": "Reddit",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-15",
      "time": "14:32:18",
      "error": "Subreddit not found"
    },
    {
      "platform": "Telegram",
      "status": "success",
      "posted_url": "https://t.me/c/123456789/42",
      "public_access": false,
      "date": "2026-11-15",
      "time": "14:32:19",
      "error": null
    },
    {
      "platform": "Discord",
      "status": "success",
      "posted_url": "https://discord.com/api/webhooks/...",
      "public_access": false,
      "date": "2026-11-15",
      "time": "14:32:20",
      "error": null
    },
    {
      "platform": "Mastodon",
      "status": "success",
      "posted_url": "https://mastodon.social/@user/113456789012345678",
      "public_access": true,
      "date": "2026-11-15",
      "time": "14:32:21",
      "error": null
    },
    {
      "platform": "Bluesky",
      "status": "success",
      "posted_url": "https://bsky.app/profile/user.bsky.social/post/3kb2x...",
      "public_access": true,
      "date": "2026-11-15",
      "time": "14:32:22",
      "error": null
    }
  ]
}
```

### Validation Error Response

**Request:**
```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "No URL in this message"}'
```

**Response:**
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "message"],
      "msg": "Message must contain exactly one CTA link (URL)",
      "input": "No URL in this message"
    }
  ]
}
```

## Test Screenshots

This section documents the test results and screenshots demonstrating the implementation.

### 1. Server Startup Logs
Terminal output showing successful server startup on port 4000:
```
INFO:     Started server process [17344]
INFO:     Waiting for application startup.
INFO:app.main:Starting Automated Multi-Platform Posting System
INFO:app.main:Configured platforms: []
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:4000 (Press CTRL+C to quit)
```

### 2. Swagger UI Documentation
API documentation available at http://localhost:4000/docs showing the `/posting` endpoint with request/response schemas.
<img width="1920" height="1080" alt="Screenshot (126)" src="https://github.com/user-attachments/assets/58329fe3-c7a2-4ad2-b00d-0be248e1abda" />



### 3. Health Check Endpoint
**Request:** `GET http://localhost:4000/health`
**Response:**
```json
{
  "status": "healthy",
  "service": "Automated Multi-Platform Posting System"
}
```

### 4. Root Endpoint
**Request:** `GET http://localhost:4000/`
**Response:**
```json
{
  "message": "Automated Multi-Platform Posting System",
  "version": "1.0.0",
  "docs": "/docs",
  "configured_platforms": [],
  "all_platforms": [
    "Twitter/X",
    "LinkedIn",
    "Facebook",
    "Reddit",
    "Telegram",
    "Discord",
    "Mastodon",
    "Bluesky"
  ]
}
```

### 5. Valid Posting Request (All Platforms - Credentials Not Configured)
**Request:**
```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "Check out our latest business platform and grow your online visibility. https://example.com"}'
```

**Response:** (Shows all 8 platforms with "credentials not configured" errors - expected without API keys)
```json
{
  "success": false,
  "results": [
    {
      "platform": "Twitter/X",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "Twitter API credentials not configured"
    },
    {
      "platform": "LinkedIn",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "LinkedIn API credentials not configured"
    },
    {
      "platform": "Facebook",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "Facebook API credentials not configured"
    },
    {
      "platform": "Reddit",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "Reddit API credentials not configured"
    },
    {
      "platform": "Telegram",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "Telegram Bot credentials not configured"
    },
    {
      "platform": "Discord",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "Discord Webhook URL not configured"
    },
    {
      "platform": "Mastodon",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "Mastodon credentials not configured"
    },
    {
      "platform": "Bluesky",
      "status": "failed",
      "posted_url": null,
      "public_access": false,
      "date": "2026-11-16",
      "time": "12:31:41",
      "error": "Bluesky credentials not configured"
    }
  ]
}
```

### 6. Validation Error - No URL
**Request:**
```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "No URL in this message"}'
```

**Response:** (HTTP 422)
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "message"],
      "msg": "Value error, Message must contain exactly one CTA link (URL)",
      "input": "No URL in this message"
    }
  ]
}
```

### 7. Validation Error - Multiple URLs
**Request:**
```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "Two URLs https://a.com and https://b.com"}'
```

**Response:** (HTTP 422)
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "message"],
      "msg": "Value error, Message must contain exactly one CTA link (URL)",
      "input": "Two URLs https://a.com and https://b.com"
    }
  ]
}
```

### 8. Validation Error - Invalid URL Format
**Request:**
```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "Check out https://not-a-valid-url"}'
```

**Response:** (HTTP 422)
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "message"],
      "msg": "Value error, Invalid URL format",
      "input": "Check out https://not-a-valid-url"
    }
  ]
}
```

### 9. Validation Error - Message Too Long (>200 chars)
**Request:**
```bash
curl -X POST http://localhost:4000/posting \
  -H "Content-Type: application/json" \
  -d '{"message": "aaaaaaaa... (201 chars) ... https://example.com"}'
```

**Response:** (HTTP 422)
```json
{
  "detail": [
    {
      "type": "string_too_long",
      "loc": ["body", "message"],
      "msg": "String should have at most 200 characters",
      "input": "aaaaaaaa... (201 chars) ... https://example.com"
    }
  ]
}
```

### 10. Unit Tests Passing
**Command:** `pytest tests/ -v`
**Output:** 13 tests passed covering:
- Root endpoint
- Health endpoint
- Valid post request
- Invalid message (too long, no URL, multiple URLs, invalid URL, empty)
- Schema validation
- Posting service initialization
- Platform result schema
- Mock platform success/failure

---

## Screenshots Placeholder

Add actual screenshots to the `docs/` folder and reference them here:

### Swagger UI Documentation

<img width="1920" height="1080" alt="Screenshot (126)" src="https://github.com/user-attachments/assets/dcc78adc-399b-4768-b089-cd05fde7af23" />


### Successful Posting Response
<img width="1920" height="1080" alt="Screenshot (114)" src="https://github.com/user-attachments/assets/74e68633-20f2-4a0e-a00b-caa5217fe987" />
<img width="1920" height="1080" alt="Screenshot (115)" src="https://github.com/user-attachments/assets/7ef245de-f97f-4e97-ba91-512cfccd3b77" />
<img width="1920" height="1080" alt="Screenshot (118)" src="https://github.com/user-attachments/assets/4c3f17ce-1e2f-471b-927e-26b58982611b" />


### Validation Error
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/ad4ff6b4-8bfb-4415-abcf-f766cbe35f8b" />
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/b7db73bd-3218-463f-adb7-bf0ea4a7b26a" />
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/7a2ce7a6-c250-4010-a569-a65f5d5431b1" />
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/e3733371-853b-439d-9410-dbc353abc0b7" />
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/cd987511-a2aa-4f24-a23f-3d84e85afa5e" />
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/31156a5f-9496-4de5-96cc-206546fbd198" />

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/6c75d6c0-7eac-4f30-bdce-fa804192ca62" />

### Health Check
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/78feec35-9c37-478f-b70a-3a7fcfe228bb" />


### Test Results
<img width="1920" height="1080" alt="Screenshot (135)" src="https://github.com/user-attachments/assets/244a8a87-a278-4c9f-a9c9-1ab7cf0041f8" />




## Error Handling

- **Platform failures are isolated**: One platform failing doesn't affect others
- **Detailed error messages**: Each failed platform returns specific error details
- **Network timeouts**: 30-second timeout per platform request
- **Graceful degradation**: Returns partial results even if some platforms fail
- **LLM failures**: Falls back to rule-based query understanding

## Security Considerations

- All credentials stored in `.env` file (never committed)
- `.env` added to `.gitignore`
- HTTPS enforced for all API communications
- Input validation prevents injection attacks
- Rate limiting can be added via middleware
- Only publicly available information is discovered

## Implementation Notes

### Limitations & Known Issues

1. **LinkedIn/Facebook/Instagram/Threads**: No official public search APIs - uses Google site: search which may have rate limits
2. **WhatsApp**: Only discovers public wa.me links, cannot access private contacts
3. **Email/Phone**: Only extracts from publicly accessible pages
4. **Rate Limits**: Google Custom Search API limited to 100 queries/day free; SerpAPI recommended for production
5. **Profile Verification**: System cannot verify profile authenticity beyond public visibility

### Future Improvements

- Add official LinkedIn Sales Navigator API integration
- Implement Facebook Graph API search with proper permissions
- Add proxy rotation for large-scale discovery
- Implement persistent caching layer (Redis)
- Add webhook notifications for long-running searches
- Support for additional platforms (TikTok, GitHub, etc.)

## License

This project is created for the Python Practical Test assignment.

## Contact

For questions about this implementation, please refer to the GitHub repository issues.
