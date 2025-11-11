# 🤖 RAG-Enhanced Interview Prep Bot

An intelligent interview preparation bot that uses **RAG (Retrieval-Augmented Generation)** to generate company-specific technical interview questions.

## 🌟 Key Features

### 1. **RAG Architecture**
- **Retrieval**: Scrapes web for company-specific context
- **Augmentation**: Enriches AI prompts with retrieved data
- **Generation**: Creates tailored interview questions

### 2. **Multi-Source Web Scraping**
- DuckDuckGo search (no API limits or blocking)
- Glassdoor interview reviews
- Blind community discussions  
- LeetCode company tags
- GitHub discussions
- Built-in tech stack database (9+ major companies)

### 3. **Smart AI Generation**
- Uses Azure OpenAI with retrieved context
- Generates 20 detailed questions per company/role
- Includes sample answers, key points, and tips
- Automatically tries 3 different API versions
- Falls back gracefully if API unavailable

### 4. **Context-Enhanced Fallback**
- Detects tech stack from web scraping
- Generates tech-specific questions (Python, React, Kubernetes, etc.)
- Customizes answers for specific companies
- Creates 10+ questions even without AI API

### 5. **Database Caching**
- Saves all generated questions
- 100 pre-loaded CS fundamental questions
- No duplicate API calls
- Instant retrieval for repeated queries

## 🚀 Quick Start

### Installation
```bash
cd /Users/vedanshrai/Desktop/Agent
# No external dependencies needed! Uses Python stdlib
```

### Configuration
Create `.env` file:
```bash
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=https://your-endpoint.cognitiveservices.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4
```

### Usage
```bash
python3 run_bot.py
```

Then enter:
- **Company**: `Netflix`, `Google`, `Meta`, etc.
- **Role**: `Software Engineer`, `Backend Engineer`, etc.

## 📊 How RAG Works

```
User Input (Company + Role)
    ↓
[1] Check Database Cache
    ↓ (if not found)
[2] WEB SCRAPING (Retrieval)
    ├─ Search DuckDuckGo
    ├─ Extract interview insights
    ├─ Get tech stack info
    └─ Collect company context
    ↓
[3] AI GENERATION (Augmentation)
    ├─ Build context-aware prompt
    ├─ Call Azure OpenAI API
    └─ Parse JSON response
    ↓
[4] FALLBACK (if AI fails)
    ├─ Use retrieved context
    ├─ Generate tech-specific questions
    └─ Customize for company/role
    ↓
[5] Save to Database & Display
```

## 🎯 Example Output

### For Netflix Backend Engineer:
```
🔍 No questions found for 'Netflix' - 'Backend Engineer'
🌐 Searching web for interview insights...
📡 Searching: Glassdoor, Blind, LeetCode, GitHub...
✅ Retrieved context from 4 sources

Context Retrieved:
- Tech Stack: Java, Python, Node.js, React, AWS, Cassandra, Kafka
- Interview Tips: Focus on scalability, microservices, streaming
- Company Info: 15,000+ microservices, 200M+ subscribers

🤖 Generating questions using AI with retrieved context...
✅ Generated 10 questions!
```

### Sample Generated Question:
```
Q1. [Hard] System Design

How does Netflix handle deployment and scaling? Explain container orchestration.

SAMPLE ANSWER:
Kubernetes orchestrates containers, managing deployment, scaling, and 
self-healing. Key concepts: Pods, Services, Deployments, HPA. At Netflix, 
this ensures high availability for 200M+ subscribers across 15,000+ microservices.

KEY POINTS:
1. Understand Kubernetes architecture
2. Explain Netflix's microservices approach  
3. Discuss auto-scaling and load balancing
4. Connect to Backend Engineer responsibilities

TIPS:
Research Netflix's tech stack. Relate theory to their specific use cases.
```

## 📚 Database Structure

```json
{
  "general": {
    "software engineer": [100 CS fundamental questions]
  },
  "netflix": {
    "backend engineer": [10 company-specific questions]
  },
  "spotify": {
    "backend engineer": [10 context-enhanced questions]
  }
}
```

## 🔧 Technical Details

### RAG Components

1. **Retriever** (`retrieve_interview_context`)
   - Makes 4 targeted search queries
   - Extracts text snippets from search results
   - Categorizes: tech_stack, interview_tips, company_info
   - Rate limiting: 0.5s between requests

2. **Generator** (`generate_questions_with_ai`)
   - Context-aware prompt construction
   - Truncates context to 500 chars per category
   - JSON-structured output
   - Error handling with fallback

3. **Fallback** (`generate_fallback_questions`)
   - Tech stack detection (Python, React, K8s, etc.)
   - Dynamic question generation
   - Company/role customization
   - 10 base CS questions + tech-specific questions

### Built-in Tech Stack Knowledge
- Google: C++, Java, Python, Go, TensorFlow, Kubernetes
- Meta: React, Python, PyTorch, GraphQL, Cassandra
- Amazon: Java, Python, AWS, DynamoDB, Lambda
- Microsoft: C#, .NET, Azure, TypeScript
- Apple: Swift, Objective-C, Metal, Core ML
- Netflix: Java, Python, Node.js, Cassandra, Kafka
- Uber: Go, Java, Python, Kafka, PostgreSQL
- Airbnb: Ruby, React, Kubernetes, MySQL
- Tesla: Python, C++, React, AWS, PostgreSQL

## 🎓 Best Practices

### For General CS Fundamentals:
```bash
Company: general
Role: software engineer
→ Shows 100 pre-loaded questions
```

### For Company-Specific Prep:
```bash
Company: Netflix
Role: Machine Learning Engineer
→ Retrieves context → Generates ML + Netflix-specific questions
```

### For New Companies:
```bash
Company: Stripe
Role: Frontend Engineer
→ Scrapes web → Generates React/TypeScript questions
```

## 🛠 Files

- `smart_bot.py` - Main bot with RAG implementation (24KB)
- `run_bot.py` - Launcher with env loading (811B)
- `questions_database.json` - Cached questions (296KB+)
- `.env` - Azure OpenAI credentials (not in repo)
- `README.md` - This file

## 🔒 Privacy & Rate Limiting

- Uses DuckDuckGo (no tracking)
- 0.5s delay between requests
- Caches all results locally
- No personal data collected
- All questions stored locally

## 🚨 Error Handling

1. **Azure OpenAI unavailable**: Falls back to context-enhanced templates
2. **Web scraping fails**: Uses built-in tech stack database
3. **No context found**: Generates generic CS questions
4. **Invalid deployment**: Tries 3 different API versions

## 📈 Future Enhancements

- [ ] Add more tech companies to database
- [ ] Implement vector embeddings for better retrieval
- [ ] Add behavioral question generation
- [ ] Support for different AI providers (OpenAI, Anthropic)
- [ ] Web UI for easier interaction
- [ ] Export questions to PDF/Markdown

## 🤝 Contributing

This is a personal project for interview prep. Feel free to fork and customize!

## 📝 License

MIT License - Use freely for interview preparation

---

**Built with ❤️ for interview prep | Powered by RAG + Azure OpenAI**
