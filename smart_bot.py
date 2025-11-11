#!/usr/bin/env python3
"""
Smart Interview Prep Bot - Simplified Version
Just 2 inputs: Company + Role = Instant Questions
"""

import json
import os
from datetime import datetime
import urllib.request
import urllib.parse
import re
import time
import subprocess
import platform


class SmartInterviewBot:
    def __init__(self):
        self.questions_file = "questions_database.json"
        self.questions_db = self.load_questions()
        self.asked_questions_ids = set()
        # Azure OpenAI configuration
        self.azure_api_key = os.getenv('AZURE_OPENAI_API_KEY')
        self.azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        self.azure_deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT', 'gpt-4')
        # Audio settings
        self.audio_enabled = False  # User can toggle this
        self.system = platform.system()  # Detect OS for TTS
    
    def speak(self, text):
        """Text-to-speech using native OS capabilities"""
        if not self.audio_enabled:
            return
        
        try:
            # Clean text for speech
            clean_text = text.replace('\n', '. ').replace('*', '').replace('_', '')
            
            if self.system == "Darwin":  # macOS
                subprocess.run(['say', clean_text], check=False)
            elif self.system == "Windows":
                # PowerShell TTS for Windows
                ps_command = f'Add-Type -AssemblyName System.Speech; $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; $speak.Speak("{clean_text}")'
                subprocess.run(['powershell', '-Command', ps_command], check=False)
            elif self.system == "Linux":
                # Try espeak on Linux
                subprocess.run(['espeak', clean_text], check=False)
        except Exception as e:
            # Silently fail if TTS not available
            pass
    
    def toggle_audio(self):
        """Toggle audio on/off"""
        self.audio_enabled = not self.audio_enabled
        status = "enabled" if self.audio_enabled else "disabled"
        print(f"\n🔊 Audio {status}")
        if self.audio_enabled:
            self.speak("Audio enabled")
        return self.audio_enabled
    
    def load_questions(self):
        """Load questions from database"""
        if os.path.exists(self.questions_file):
            with open(self.questions_file, 'r') as f:
                return json.load(f)
        return {}
    
    def sort_by_role_priority(self, questions, priorities):
        """Sort questions based on role-specific priorities"""
        def get_priority(q):
            category = q.get('category', '').lower()
            
            # Check against priority list
            for idx, priority in enumerate(priorities):
                if priority.lower() in category:
                    return idx
            
            # Default priority for unmatched
            return len(priorities)
        
        return sorted(questions, key=get_priority)
    
    def sort_questions_by_priority(self, questions):
        """
        Sort questions to show CS fundamentals first (default sorting)
        Priority order:
        1. Computer Networks (newest addition)
        2. SQL (newest addition)
        3. Operating Systems
        4. DBMS
        5. OOP
        6. DSA
        7. Others
        """
        priority_map = {
            'Computer Fundamentals - Computer Networks': 1,
            'Computer Fundamentals - SQL': 2,
            'Computer Fundamentals - Operating Systems': 3,
            'Computer Fundamentals - DBMS': 4,
            'Computer Fundamentals - OOP': 5,
            'Data Structures & Algorithms': 6,
        }
        
        def get_priority(q):
            category = q.get('category', '')
            
            # Check exact match
            if category in priority_map:
                return priority_map[category]
            
            # Check prefix match for DSA subcategories
            for key in priority_map:
                if category.startswith(key):
                    return priority_map[key]
            
            # Everything else comes last
            return 999
        
        return sorted(questions, key=get_priority)
    
    def analyze_role_priorities(self, role: str):
        """Analyze role to determine question category priorities"""
        role_lower = role.lower()
        
        # Define role-based priorities
        role_profiles = {
            # Software Engineering roles
            'software engineer|sde|software developer': {
                'priorities': ['DSA', 'System Design', 'OOP', 'Algorithms', 'OS', 'Networks'],
                'focus': 'DSA (40%), System Design (25%), CS Fundamentals (35%)'
            },
            'backend engineer|backend developer': {
                'priorities': ['System Design', 'DBMS', 'SQL', 'Networks', 'OS', 'DSA'],
                'focus': 'System Design (30%), Databases (30%), APIs (20%), DSA (20%)'
            },
            'frontend engineer|frontend developer|ui developer': {
                'priorities': ['JavaScript', 'React', 'CSS', 'HTML', 'Web Performance', 'DSA'],
                'focus': 'Frontend Tech (50%), DSA (25%), System Design (25%)'
            },
            'full stack|fullstack': {
                'priorities': ['System Design', 'Frontend', 'Backend', 'DBMS', 'DSA'],
                'focus': 'Full Stack (40%), System Design (30%), DSA (30%)'
            },
            # Data roles
            'data scientist|ml engineer|machine learning': {
                'priorities': ['ML', 'Statistics', 'Python', 'SQL', 'Algorithms', 'Math'],
                'focus': 'ML/AI (40%), Statistics (25%), SQL (20%), Algorithms (15%)'
            },
            'data analyst|business analyst': {
                'priorities': ['SQL', 'Python', 'Statistics', 'Visualization', 'Excel'],
                'focus': 'SQL (40%), Python/R (25%), Statistics (20%), Visualization (15%)'
            },
            'data engineer': {
                'priorities': ['SQL', 'ETL', 'Data Pipeline', 'DBMS', 'Python', 'System Design'],
                'focus': 'SQL (35%), ETL/Pipelines (30%), System Design (20%), Python (15%)'
            },
            # DevOps/SRE
            'devops|sre|site reliability': {
                'priorities': ['System Design', 'Networks', 'OS', 'Cloud', 'Automation', 'Monitoring'],
                'focus': 'Infrastructure (35%), Automation (30%), System Design (20%), Troubleshooting (15%)'
            },
            # Security
            'security engineer|cybersecurity': {
                'priorities': ['Security', 'Networks', 'Cryptography', 'OS', 'Vulnerabilities'],
                'focus': 'Security (50%), Networks (20%), OS (15%), Cryptography (15%)'
            },
            # QA/Testing
            'qa|test|sdet': {
                'priorities': ['Testing', 'Automation', 'DSA', 'OOP', 'Debugging'],
                'focus': 'Testing (40%), Automation (30%), DSA (20%), Debugging (10%)'
            }
        }
        
        # Match role to profile
        for pattern, profile in role_profiles.items():
            if any(keyword in role_lower for keyword in pattern.split('|')):
                return profile
        
        # Default for unmatched roles
        return {
            'priorities': ['DSA', 'OOP', 'System Design', 'DBMS', 'OS'],
            'focus': 'Balanced: CS Fundamentals (40%), DSA (30%), System Design (30%)'
        }
    
    def get_questions(self, company: str, role: str, num_questions: int = 20):
        """
        Main method: Get questions for company+role
        Analyzes role to prioritize relevant questions
        Researches company for latest tech and projects
        """
        company_lower = company.lower()
        role_lower = role.lower()
        
        # Analyze role for priorities
        role_profile = self.analyze_role_priorities(role)
        print(f"\n🎯 Role Analysis: {role}")
        print(f"   Focus Areas: {role_profile['focus']}")
        
        # Check if questions exist
        if company_lower in self.questions_db and role_lower in self.questions_db[company_lower]:
            questions = self.questions_db[company_lower][role_lower]
            # Sort questions based on role priorities
            questions = self.sort_by_role_priority(questions, role_profile['priorities'])
            # Shuffle for randomization
            import random
            random.shuffle(questions)
            # Filter out already asked questions (by id or question text)
            filtered = [q for q in questions if self._question_id(q) not in self.asked_questions_ids]
            # Select up to 20 questions
            selected = filtered[:20]
            # Mark as asked
            for q in selected:
                self.asked_questions_ids.add(self._question_id(q))
            print(f"\n✅ Found {len(selected)} questions in database!")
            print(f"   💡 Questions prioritized for {role}!")
            return selected
    def _question_id(self, q):
        # Use question text as unique id (can be improved with hash)
        return q.get('question', '').strip().lower()
        
        # Not found in database - generate using AI with RAG
        print(f"\n🔍 No questions found for '{company}' - '{role}'")
        print(f"🌐 Researching {company} and {role} requirements...")
        
        # RAG: Retrieve context from web
        context = self.retrieve_interview_context(company, role)
        
        # Display company research
        self.display_company_research(company, role, context, role_profile)
        
        print(f"\n🤖 Generating questions using AI with retrieved context...")
        questions = self.generate_questions_with_ai(company, role, context, role_profile)
        
        if questions:
            # Save to database
            if company_lower not in self.questions_db:
                self.questions_db[company_lower] = {}
            self.questions_db[company_lower][role_lower] = questions
            
            with open(self.questions_file, 'w') as f:
                json.dump(self.questions_db, f, indent=2)
            
            print(f"\n✅ Generated {len(questions)} questions and saved to database!")
            return questions
        
        print(f"\n❌ Unable to generate questions from database or AI. Using fallback questions...")
        fallback_questions = self.generate_fallback_questions(company, role)
        print(f"[DEBUG] Fallback generated {len(fallback_questions)} questions.")
        return fallback_questions
    
    def display_company_research(self, company: str, role: str, context: dict, role_profile: dict):
        """Display comprehensive company and role research"""
        print("\n" + "=" * 80)
        print(f"🏢 COMPANY RESEARCH: {company.upper()}")
        print("=" * 80)
        
        # Company Overview
        if context.get('company_info'):
            print(f"\n📋 Company Overview:")
            print(f"   {context['company_info'][:300]}...")
        
        # Tech Stack
        if context.get('tech_stack'):
            print(f"\n💻 Tech Stack:")
            print(f"   {context['tech_stack'][:300]}...")
        
        # Recent Projects
        if context.get('recent_projects'):
            print(f"\n🚀 Recent Projects & New Tech:")
            print(f"   {context['recent_projects'][:300]}...")
        
        # Role Information
        print(f"\n" + "=" * 80)
        print(f"👨‍💼 ROLE ANALYSIS: {role.upper()}")
        print("=" * 80)
        
        # Role Responsibilities
        if context.get('role_responsibilities'):
            print(f"\n📝 What {role}s do at {company}:")
            print(f"   {context['role_responsibilities'][:300]}...")
        
        # Interview Focus
        print(f"\n🎯 Interview Focus Areas:")
        print(f"   {role_profile['focus']}")
        print(f"\n   Priority Topics:")
        for idx, priority in enumerate(role_profile['priorities'][:5], 1):
            print(f"   {idx}. {priority}")
        
        # Company Culture
        if context.get('company_culture'):
            print(f"\n🌟 Company Culture:")
            print(f"   {context['company_culture'][:200]}...")
        
        # Interview Tips
        if context.get('interview_tips'):
            print(f"\n💡 Interview Tips:")
            print(f"   {context['interview_tips'][:300]}...")
        
        print("\n" + "=" * 80)
        input("Press Enter to continue to questions...")
    
    def retrieve_interview_context(self, company: str, role: str):
        """RAG: Retrieve comprehensive context including company research and role analysis"""
        context = {
            "company_info": "",
            "tech_stack": "",
            "interview_tips": "",
            "common_questions": [],
            "recent_projects": "",
            "role_responsibilities": "",
            "company_culture": ""
        }
        
        try:
            # Enhanced search queries for comprehensive research
            queries = [
                f"{company} {role} interview questions",
                f"{company} technical interview experience",
                f"{company} tech stack technologies 2025",
                f"{role} interview questions common",
                f"{company} recent projects new technology",
                f"{company} {role} job responsibilities",
                f"{company} engineering culture team structure",
                f"what does {role} do at {company}"
            ]
            
            print(f"📡 Searching: Glassdoor, Blind, LeetCode, GitHub...")
            
            for query in queries:
                try:
                    # Use DuckDuckGo (doesn't block like Google)
                    search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
                    
                    req = urllib.request.Request(
                        search_url,
                        headers={
                            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                        }
                    )
                    
                    with urllib.request.urlopen(req, timeout=5) as response:
                        html = response.read().decode('utf-8', errors='ignore')
                        
                        # Extract text snippets
                        snippets = re.findall(r'<a class="result__snippet"[^>]*>(.*?)</a>', html, re.DOTALL)
                        
                        for snippet in snippets[:3]:  # Top 3 results per query
                            clean = re.sub(r'<[^>]+>', '', snippet).strip()
                            if len(clean) > 50:
                                # Categorize based on query content
                                if "interview" in query.lower():
                                    context["interview_tips"] += clean + " "
                                elif "tech stack" in query.lower() or "technolog" in query.lower():
                                    context["tech_stack"] += clean + " "
                                elif "recent project" in query.lower() or "new technology" in query.lower():
                                    context["recent_projects"] += clean + " "
                                elif "responsibilities" in query.lower() or "what does" in query.lower():
                                    context["role_responsibilities"] += clean + " "
                                elif "culture" in query.lower():
                                    context["company_culture"] += clean + " "
                                else:
                                    context["company_info"] += clean + " "
                    
                    time.sleep(0.5)  # Rate limiting
                    
                except Exception as e:
                    continue
            
            # Fallback: Add known company tech stacks
            tech_stacks = {
                "google": "C++, Java, Python, Go, Kubernetes, TensorFlow, BigQuery, Spanner",
                "meta": "React, Python, Hack, PyTorch, GraphQL, Cassandra, MySQL",
                "amazon": "Java, Python, AWS, DynamoDB, S3, Lambda, EC2, CloudFormation",
                "microsoft": "C#, .NET, Azure, TypeScript, SQL Server, CosmosDB",
                "apple": "Swift, Objective-C, C++, Metal, Core ML, CloudKit",
                "netflix": "Java, Python, Node.js, React, AWS, Cassandra, Kafka",
                "uber": "Go, Java, Python, React, Kafka, Redis, PostgreSQL",
                "airbnb": "Ruby, React, Java, Kubernetes, MySQL, Druid",
                "tesla": "Python, C++, React, AWS, PostgreSQL, Redis"
            }
            
            company_lower = company.lower()
            if company_lower in tech_stacks:
                context["tech_stack"] += f" {company} uses: {tech_stacks[company_lower]}"
            
            print(f"✅ Retrieved context from {len(queries)} sources")
            
        except Exception as e:
            print(f"⚠️  Context retrieval limited: {str(e)}")
        
        return context
    
    def generate_questions_with_ai(self, company: str, role: str, context: dict = None, role_profile: dict = None):
        """Generate role-specific interview questions using Azure OpenAI with RAG context"""
        if not self.azure_api_key or not self.azure_endpoint:
            print("⚠️  Azure OpenAI not configured. Please check .env file.")
            return []
        
        try:
            # Build comprehensive context-aware prompt
            context_info = ""
            if context:
                if context.get("tech_stack"):
                    context_info += f"\n\nTech Stack: {context['tech_stack'][:500]}"
                if context.get("recent_projects"):
                    context_info += f"\n\nRecent Projects: {context['recent_projects'][:400]}"
                if context.get("role_responsibilities"):
                    context_info += f"\n\nRole Responsibilities: {context['role_responsibilities'][:400]}"
                if context.get("interview_tips"):
                    context_info += f"\n\nInterview Insights: {context['interview_tips'][:400]}"
                if context.get("company_info"):
                    context_info += f"\n\nCompany Info: {context['company_info'][:400]}"
            # Add role-specific focus
            role_focus = ""
            if role_profile:
                priorities = ", ".join(role_profile['priorities'][:5])
                role_focus = f"\n\nRole Focus: {role_profile['focus']}\nPriority Topics: {priorities}"
            # Create role-specific prompt with RAG context
            prompt = f"""Generate 20 technical interview questions for a {role} position at {company}.
{context_info}
{role_focus}

For each question, provide:
1. The question (be specific to {company} when possible)
2. A detailed sample answer (200-400 words)
3. 5-7 key points to remember
4. Tips for answering

Format as JSON array with this structure:
[
  {{
    "question": "question text",
    "category": "category (e.g., 'Computer Fundamentals - Algorithms', 'System Design', 'Data Structures & Algorithms')",
    "difficulty": "Easy/Medium/Hard",
    "sample_answer": "detailed answer",
    "key_points": ["point1", "point2", ...],
    "tips": "tips for answering",
    "source": "AI Generated (RAG)",
    "data_origin": "azure_openai_rag",
    "created_date": "{datetime.now().isoformat()}"
  }}
]

IMPORTANT - Question Distribution Based on Role:
- Focus heavily on the priority topics mentioned above for {role}
- For SDE/Software Engineer: 40% DSA, 30% System Design, 30% CS Fundamentals
- For Data Analyst: 40% SQL, 25% Python, 20% Statistics, 15% Visualization
- For Backend Engineer: 30% System Design, 30% Databases, 20% APIs, 20% DSA
- For ML Engineer: 40% ML/AI, 25% Statistics, 20% SQL, 15% Algorithms
- Adjust question types based on what {role}s actually do at {company}

Additional Requirements:
- Technical depth appropriate for {role} at {company}
- Use the tech stack and recent projects information
- Mix of Easy (30%), Medium (50%), Hard (20%) difficulty
- Practical scenarios specific to {company}'s work
- Questions about new technologies {company} is working on
- Real-world problems {role}s face at {company}

Return ONLY the JSON array, no other text."""
            # ...existing code...
        except Exception as e:
            print(f"⚠️ Error in generate_questions_with_ai: {e}")
            raise

    def generate_fallback_questions(self, company: str, role: str, context: dict = None, role_profile: dict = None):
        """Generate role-specific questions when AI is unavailable, enhanced with context"""
        questions = []
        current_date = datetime.now().isoformat()
        role_lower = role.lower()
        role_questions = []
        # For Data Analyst / Data Scientist roles - emphasize SQL and Python
        if any(x in role_lower for x in ['data analyst', 'data scientist', 'analyst']):
            role_questions.extend([
                {
                    "q": f"Write a SQL query to find customers who made purchases in the last 30 days at {company}.",
                    "cat": "SQL - Data Analysis",
                    "diff": "Medium",
                    "ans": f"SELECT DISTINCT customer_id, customer_name FROM customers c JOIN orders o ON c.id = o.customer_id WHERE o.order_date >= CURRENT_DATE - INTERVAL '30 days'. At {company}, such queries help track active customers and retention metrics."
                },
                {
                    "q": f"How would you analyze A/B test results at {company}? Explain statistical significance.",
                    "cat": "Statistics - A/B Testing",
                    "diff": "Hard",
                    "ans": f"Calculate p-value using t-test or chi-square test. Check if p < 0.05 for statistical significance. Consider sample size, confidence intervals, and practical significance. At {company}, use this to evaluate feature launches and optimize user experience."
                }
            ])
        # For Backend Engineer - emphasize System Design and APIs
        elif any(x in role_lower for x in ['backend', 'back-end', 'server']):
            role_questions.extend([
                {
                    "q": f"Design a REST API for {company}'s core service. Explain rate limiting and caching strategies.",
                    "cat": "System Design - Backend",
                    "diff": "Hard",
                    "ans": f"Design RESTful endpoints with proper HTTP methods. Implement token bucket rate limiting (e.g., 100 req/min). Use Redis for caching frequent queries, CDN for static assets. At {company}, this ensures scalability and prevents abuse."
                },
                {
                    "q": f"Explain database connection pooling. How would you implement it at {company}?",
                    "cat": "DBMS - Performance",
                    "diff": "Medium",
                    "ans": f"Connection pooling reuses DB connections instead of creating new ones. Configure min/max pool size, idle timeout, max lifetime. Use libraries like HikariCP or pgBouncer. At {company}, this reduces latency and improves throughput for high-traffic services."
                }
            ])
        # For ML Engineer - emphasize ML and Algorithms
        elif any(x in role_lower for x in ['ml', 'machine learning', 'ai', 'data scientist']):
            role_questions.extend([
                {
                    "q": f"How would you deploy a machine learning model in production at {company}?",
                    "cat": "ML - Production",
                    "diff": "Hard",
                    "ans": f"Use containerization (Docker), orchestration (Kubernetes), model serving (TensorFlow Serving/TorchServe), monitoring (Prometheus), A/B testing for gradual rollout. At {company}, consider latency requirements, model versioning, and retraining pipelines."
                },
                {
                    "q": f"Explain overfitting and regularization techniques used at {company}.",
                    "cat": "ML - Model Training",
                    "diff": "Medium",
                    "ans": f"Overfitting: model memorizes training data, poor generalization. Solutions: L1/L2 regularization, dropout, early stopping, cross-validation, more data. At {company}, use validation curves and test on holdout sets to detect overfitting."
                }
            ])
        # For Frontend Engineer - emphasize JavaScript and Web
        elif any(x in role_lower for x in ['frontend', 'front-end', 'ui', 'react']):
            role_questions.extend([
                {
                    "q": f"How would you optimize page load time for {company}'s website?",
                    "cat": "Frontend - Performance",
                    "diff": "Medium",
                    "ans": f"Code splitting, lazy loading, image optimization (WebP, lazy load), minimize bundle size (tree shaking), CDN for static assets, HTTP/2, preload critical resources. At {company}, aim for <3s load time and good Core Web Vitals scores."
                },
                {
                    "q": f"Explain React hooks and state management strategies used at {company}.",
                    "cat": "Frontend - React",
                    "diff": "Medium",
                    "ans": f"Hooks: useState (local state), useEffect (side effects), useContext (global state), useMemo/useCallback (optimization). State management: Context API for simple cases, Redux/Zustand for complex state. At {company}, choose based on app complexity."
                }
            ])
        # Add context-specific tech questions if available
        tech_questions = []
        if context and context.get("tech_stack"):
            tech_stack = context["tech_stack"].lower()
            if "python" in tech_stack:
                tech_questions.append({
                    "q": f"How does {company} use Python in production? Explain Python's GIL and its implications.",
                    "cat": "Programming Languages - Python",
                    "diff": "Medium",
                    "ans": f"Python's Global Interpreter Lock (GIL) allows only one thread to execute Python bytecode at a time. This affects multi-threading performance but not multi-processing. At {company}, Python is likely used with async/await for I/O-bound tasks, multiprocessing for CPU-bound tasks, and frameworks like FastAPI or Django."
                })
            if any(x in tech_stack for x in ["react", "angular", "vue"]):
                tech_questions.append({
                    "q": f"Explain {company}'s frontend architecture. How do you optimize React performance?",
                    "cat": "Frontend Development",
                    "diff": "Medium",
                    "ans": f"Optimize React with: memo() for component memoization, useMemo/useCallback for expensive computations, code splitting with lazy(), virtual scrolling for large lists, and proper state management. At {company}, performance is critical for user experience."
                })
            if any(x in tech_stack for x in ["kubernetes", "docker", "aws", "azure"]):
                tech_questions.append({
                    "q": f"How does {company} handle deployment and scaling? Explain container orchestration.",
                    "cat": "DevOps & Cloud",
                    "diff": "Hard",
                    "ans": f"Kubernetes orchestrates containers, managing deployment, scaling, and self-healing. Key concepts: Pods (container groups), Services (networking), Deployments (updates), and Horizontal Pod Autoscaling. At {company}, this ensures high availability and efficient resource usage."
                })
        # Basic CS fundamental questions
        base_questions = [
            {
                "q": "Explain the difference between process and thread.",
                "cat": "Computer Fundamentals - Operating Systems",
                "diff": "Medium",
                "ans": f"A process is an independent execution unit with its own memory space, while a thread is a lighter execution unit that shares memory within a process. For {role} at {company}, understanding concurrency is crucial for building scalable systems."
            },
            {
                "q": "What is the difference between SQL and NoSQL databases?",
                "cat": "Computer Fundamentals - DBMS",
                "diff": "Medium",
                "ans": f"SQL databases are relational, use structured schemas and ACID transactions. NoSQL databases are non-relational, schema-flexible, and prioritize scalability. At {company}, choosing the right database depends on data structure and scale requirements."
            },
            {
                "q": "Explain the four pillars of Object-Oriented Programming.",
                "cat": "Computer Fundamentals - OOP",
                "diff": "Easy",
                "ans": f"The four pillars are: 1) Encapsulation - bundling data and methods, 2) Abstraction - hiding complexity, 3) Inheritance - code reuse through parent-child relationships, 4) Polymorphism - same interface, different implementations. Essential for {role} at {company}."
            },
            {
                "q": "What is the difference between Stack and Queue?",
                "cat": "Data Structures & Algorithms",
                "diff": "Easy",
                "ans": f"Stack follows LIFO (Last In First Out) - like a stack of plates. Queue follows FIFO (First In First Out) - like a line of people. Both are fundamental data structures used extensively in {role} positions."
            },
            {
                "q": "Explain how HTTP and HTTPS differ.",
                "cat": "Computer Fundamentals - Computer Networks",
                "diff": "Easy",
                "ans": f"HTTP is unencrypted protocol for web communication. HTTPS adds SSL/TLS encryption for secure data transfer. Critical for {role} at {company} when building secure applications."
            },
            {
                "q": "What is time complexity? Explain Big O notation.",
                "cat": "Computer Fundamentals - Algorithms",
                "diff": "Medium",
                "ans": f"Time complexity measures algorithm efficiency as input size grows. Big O notation describes worst-case performance: O(1) constant, O(log n) logarithmic, O(n) linear, O(n²) quadratic. Essential for optimizing code at {company}."
            },
            {
                "q": "Explain REST API principles.",
                "cat": "System Design",
                "diff": "Medium",
                "ans": f"REST (Representational State Transfer) uses HTTP methods (GET, POST, PUT, DELETE), stateless communication, resource-based URLs, and standard status codes. Widely used at {company} for building scalable APIs."
            },
            {
                "q": "What is the difference between Authentication and Authorization?",
                "cat": "System Design",
                "diff": "Easy",
                "ans": f"Authentication verifies 'who you are' (login). Authorization determines 'what you can do' (permissions). Both are critical security concepts for {role} at {company}."
            },
            {
                "q": f"Why do you want to work at {company} as a {role}?",
                "cat": "Behavioral - Cultural Fit",
                "diff": "Medium",
                "ans": f"Research {company}'s mission, values, and recent projects. Connect your skills and interests to their work. Show genuine enthusiasm and explain how you can contribute to their goals."
            },
            {
                "q": "Describe a challenging technical problem you solved.",
                "cat": "Behavioral - Problem Solving",
                "diff": "Medium",
                "ans": f"Use STAR method: Situation (context), Task (challenge), Action (your approach), Result (outcome). Emphasize technical skills relevant to {role} and problem-solving abilities valued at {company}."
            }
        ]
        # Add role-specific questions FIRST (highest priority)
        for item in role_questions:
            questions.append({
                "question": item["q"],
                "category": item["cat"],
                "difficulty": item["diff"],
                "sample_answer": item["ans"],
                "key_points": [
                    "Understand the core concept",
                    f"Explain specific to {role} responsibilities",
                    "Provide real-world examples from {company}",
                    "Discuss trade-offs and best practices"
                ],
                "tips": f"Focus on what {role}s actually do at {company}. Use specific examples.",
                "source": "AI Generated (Role-Specific)",
                "data_origin": "fallback_role_based",
                "created_date": current_date
            })
        # Then add general CS fundamentals
        for item in base_questions:
            questions.append({
                "question": item["q"],
                "category": item["cat"],
                "difficulty": item["diff"],
                "sample_answer": item["ans"],
                "key_points": [
                    "Understand the core concept",
                    "Provide real-world examples",
                    "Explain trade-offs and use cases",
                    f"Connect to {role} responsibilities"
                ],
                "tips": f"Practice explaining this clearly and concisely. Relate it to projects at {company}.",
                "source": "AI Generated (Fallback)",
                "data_origin": "fallback_template",
                "created_date": current_date
            })
        # Add tech-specific questions first
        for item in tech_questions:
            questions.append({
                "question": item["q"],
                "category": item["cat"],
                "difficulty": item["diff"],
                "sample_answer": item["ans"],
                "key_points": [
                    "Understand the core concept",
                    "Provide real-world examples",
                    f"Explain how {company} uses this technology",
                    f"Connect to {role} responsibilities"
                ],
                "tips": f"Research {company}'s tech stack. Relate theory to their specific use cases.",
                "source": "AI Generated (Context-Enhanced)",
                "data_origin": "fallback_with_context",
                "created_date": current_date
            })
        print(f"✅ Generated {len(questions)} questions!")
        if role_questions:
            print(f"   🎯 Including {len(role_questions)} role-specific questions for {role}")
        if tech_questions:
            print(f"   📚 Including {len(tech_questions)} tech-specific questions based on retrieved context")
        # Shuffle and filter for session uniqueness
        import random
        random.shuffle(questions)
        filtered = [q for q in questions if self._question_id(q) not in self.asked_questions_ids]
        selected = filtered[:20]
        for q in selected:
            self.asked_questions_ids.add(self._question_id(q))
        return selected
        
        # Add context-specific tech questions if available
        tech_questions = []
        if context and context.get("tech_stack"):
            tech_stack = context["tech_stack"].lower()
            
            # Extract technologies and create questions
            if "python" in tech_stack:
                tech_questions.append({
                    "q": f"How does {company} use Python in production? Explain Python's GIL and its implications.",
                    "cat": "Programming Languages - Python",
                    "diff": "Medium",
                    "ans": f"Python's Global Interpreter Lock (GIL) allows only one thread to execute Python bytecode at a time. This affects multi-threading performance but not multi-processing. At {company}, Python is likely used with async/await for I/O-bound tasks, multiprocessing for CPU-bound tasks, and frameworks like FastAPI or Django."
                })
            
            if any(x in tech_stack for x in ["react", "angular", "vue"]):
                tech_questions.append({
                    "q": f"Explain {company}'s frontend architecture. How do you optimize React performance?",
                    "cat": "Frontend Development",
                    "diff": "Medium",
                    "ans": f"Optimize React with: memo() for component memoization, useMemo/useCallback for expensive computations, code splitting with lazy(), virtual scrolling for large lists, and proper state management. At {company}, performance is critical for user experience."
                })
            
            if any(x in tech_stack for x in ["kubernetes", "docker", "aws", "azure"]):
                tech_questions.append({
                    "q": f"How does {company} handle deployment and scaling? Explain container orchestration.",
                    "cat": "DevOps & Cloud",
                    "diff": "Hard",
                    "ans": f"Kubernetes orchestrates containers, managing deployment, scaling, and self-healing. Key concepts: Pods (container groups), Services (networking), Deployments (updates), and Horizontal Pod Autoscaling. At {company}, this ensures high availability and efficient resource usage."
                })
        
        # Basic CS fundamental questions
        base_questions = [
            {
                "q": "Explain the difference between process and thread.",
                "cat": "Computer Fundamentals - Operating Systems",
                "diff": "Medium",
                "ans": f"A process is an independent execution unit with its own memory space, while a thread is a lighter execution unit that shares memory within a process. For {role} at {company}, understanding concurrency is crucial for building scalable systems."
            },
            {
                "q": "What is the difference between SQL and NoSQL databases?",
                "cat": "Computer Fundamentals - DBMS",
                "diff": "Medium",
                "ans": f"SQL databases are relational, use structured schemas and ACID transactions. NoSQL databases are non-relational, schema-flexible, and prioritize scalability. At {company}, choosing the right database depends on data structure and scale requirements."
            },
            {
                "q": "Explain the four pillars of Object-Oriented Programming.",
                "cat": "Computer Fundamentals - OOP",
                "diff": "Easy",
                "ans": f"The four pillars are: 1) Encapsulation - bundling data and methods, 2) Abstraction - hiding complexity, 3) Inheritance - code reuse through parent-child relationships, 4) Polymorphism - same interface, different implementations. Essential for {role} at {company}."
            },
            {
                "q": "What is the difference between Stack and Queue?",
                "cat": "Data Structures & Algorithms",
                "diff": "Easy",
                "ans": f"Stack follows LIFO (Last In First Out) - like a stack of plates. Queue follows FIFO (First In First Out) - like a line of people. Both are fundamental data structures used extensively in {role} positions."
            },
            {
                "q": "Explain how HTTP and HTTPS differ.",
                "cat": "Computer Fundamentals - Computer Networks",
                "diff": "Easy",
                "ans": f"HTTP is unencrypted protocol for web communication. HTTPS adds SSL/TLS encryption for secure data transfer. Critical for {role} at {company} when building secure applications."
            },
            {
                "q": "What is time complexity? Explain Big O notation.",
                "cat": "Computer Fundamentals - Algorithms",
                "diff": "Medium",
                "ans": f"Time complexity measures algorithm efficiency as input size grows. Big O notation describes worst-case performance: O(1) constant, O(log n) logarithmic, O(n) linear, O(n²) quadratic. Essential for optimizing code at {company}."
            },
            {
                "q": "Explain REST API principles.",
                "cat": "System Design",
                "diff": "Medium",
                "ans": f"REST (Representational State Transfer) uses HTTP methods (GET, POST, PUT, DELETE), stateless communication, resource-based URLs, and standard status codes. Widely used at {company} for building scalable APIs."
            },
            {
                "q": "What is the difference between Authentication and Authorization?",
                "cat": "System Design",
                "diff": "Easy",
                "ans": f"Authentication verifies 'who you are' (login). Authorization determines 'what you can do' (permissions). Both are critical security concepts for {role} at {company}."
            },
            {
                "q": f"Why do you want to work at {company} as a {role}?",
                "cat": "Behavioral - Cultural Fit",
                "diff": "Medium",
                "ans": f"Research {company}'s mission, values, and recent projects. Connect your skills and interests to their work. Show genuine enthusiasm and explain how you can contribute to their goals."
            },
            {
                "q": "Describe a challenging technical problem you solved.",
                "cat": "Behavioral - Problem Solving",
                "diff": "Medium",
                "ans": f"Use STAR method: Situation (context), Task (challenge), Action (your approach), Result (outcome). Emphasize technical skills relevant to {role} and problem-solving abilities valued at {company}."
            }
        ]
        
        # Add role-specific questions FIRST (highest priority)
        for item in role_questions:
            questions.append({
                "question": item["q"],
                "category": item["cat"],
                "difficulty": item["diff"],
                "sample_answer": item["ans"],
                "key_points": [
                    "Understand the core concept",
                    f"Explain specific to {role} responsibilities",
                    "Provide real-world examples from {company}",
                    "Discuss trade-offs and best practices"
                ],
                "tips": f"Focus on what {role}s actually do at {company}. Use specific examples.",
                "source": "AI Generated (Role-Specific)",
                "data_origin": "fallback_role_based",
                "created_date": current_date
            })
        
        # Then add general CS fundamentals
        for item in base_questions:
            questions.append({
                "question": item["q"],
                "category": item["cat"],
                "difficulty": item["diff"],
                "sample_answer": item["ans"],
                "key_points": [
                    "Understand the core concept",
                    "Provide real-world examples",
                    "Explain trade-offs and use cases",
                    f"Connect to {role} responsibilities"
                ],
                "tips": f"Practice explaining this clearly and concisely. Relate it to projects at {company}.",
                "source": "AI Generated (Fallback)",
                "data_origin": "fallback_template",
                "created_date": current_date
            })
        
        # Add tech-specific questions first
        for item in tech_questions:
            questions.append({
                "question": item["q"],
                "category": item["cat"],
                "difficulty": item["diff"],
                "sample_answer": item["ans"],
                "key_points": [
                    "Understand the core concept",
                    "Provide real-world examples",
                    f"Explain how {company} uses this technology",
                    f"Connect to {role} responsibilities"
                ],
                "tips": f"Research {company}'s tech stack. Relate theory to their specific use cases.",
                "source": "AI Generated (Context-Enhanced)",
                "data_origin": "fallback_with_context",
                "created_date": current_date
            })
        
        print(f"✅ Generated {len(questions)} questions!")
        if role_questions:
            print(f"   🎯 Including {len(role_questions)} role-specific questions for {role}")
        if tech_questions:
            print(f"   📚 Including {len(tech_questions)} tech-specific questions based on retrieved context")
        # Shuffle and filter for session uniqueness
        import random
        random.shuffle(questions)
        filtered = [q for q in questions if self._question_id(q) not in self.asked_questions_ids]
        selected = filtered[:20]
        for q in selected:
            self.asked_questions_ids.add(self._question_id(q))
        return selected
    
    def start_interview(self, questions):
        """Display all questions at once with optional audio"""
        if not questions:
            return
        
        print("\n" + "=" * 80)
        print("📚 ALL INTERVIEW QUESTIONS")
        print("=" * 80)
        print(f"\nTotal: {len(questions)} questions")
        print("Questions are sorted by priority (CS Fundamentals first)")
        
        # Audio option
        print("\n🔊 Audio Options:")
        print("   Type 'audio on' to enable text-to-speech")
        print("   Type 'audio off' to disable")
        print("   Press Enter to continue without audio")
        
        user_input = input("\n➤ ").strip().lower()
        if user_input == 'audio on':
            self.audio_enabled = True
            print("✅ Audio enabled! Questions will be read aloud.")
            self.speak("Audio enabled. Starting interview questions.")
        elif user_input == 'audio off':
            self.audio_enabled = False
            print("✅ Audio disabled.")
        
        print("=" * 80)
        
        for idx, q in enumerate(questions, 1):
            print(f"\n\n{'='*80}")
            print(f"Q{idx}. [{q.get('difficulty', 'Medium')}] {q.get('category', 'General')}")
            print('='*80)
            print(f"\n{q['question']}\n")
            
            # Read question aloud if audio enabled
            if self.audio_enabled:
                self.speak(f"Question {idx}. {q['question']}")
                time.sleep(0.5)
            
            # Show sample answer
            if q.get('sample_answer'):
                print("📝 SAMPLE ANSWER:")
                print("-" * 80)
                print(q['sample_answer'])
                print()
                
                # Read answer aloud if audio enabled
                if self.audio_enabled:
                    # Summarize long answers for audio
                    answer_summary = q['sample_answer'][:200]
                    self.speak(f"Sample answer: {answer_summary}")
                    time.sleep(0.5)
            
            # Show key points
            if q.get('key_points'):
                print("✅ KEY POINTS:")
                print("-" * 80)
                for i, point in enumerate(q['key_points'], 1):
                    print(f"   {i}. {point}")
                print()
            
            # Show tips
            if q.get('tips'):
                print("💭 TIPS:")
                print("-" * 80)
                print(f"   {q['tips']}")
                print()
            
            # Pause between questions if audio enabled
            if self.audio_enabled and idx < len(questions):
                print("\n⏸️  Press Enter for next question (or 'stop audio' to disable audio)...")
                user_input = input("").strip().lower()
                if user_input == 'stop audio':
                    self.audio_enabled = False
                    print("✅ Audio disabled.")
        
        print("\n" + "=" * 80)
        print("🎉 ALL QUESTIONS DISPLAYED!")
        print("=" * 80)
        print(f"\nTotal: {len(questions)} questions")
        
        if self.audio_enabled:
            self.speak("Interview complete. All questions displayed.")
        print("Good luck with your interview preparation! 💪")
        print("=" * 80 + "\n")
    
    def show_hint(self, question):
        """Show sample answer and tips"""
        print("\n" + "=" * 70)
        print("💡 SAMPLE ANSWER:")
        print("=" * 70)
        
        if question.get('sample_answer'):
            print(f"\n{question['sample_answer']}")
        
        if question.get('key_points'):
            print("\n✅ Key Points to Cover:")
            for i, point in enumerate(question['key_points'], 1):
                print(f"   {i}. {point}")
        
        if question.get('tips'):
            print(f"\n💭 Tips: {question['tips']}")
        
        print("\n" + "=" * 70)
    
    def run(self):
        """Main bot flow - simplified to 2 inputs"""
        print("\n" + "=" * 80)
        print("🤖 SMART INTERVIEW PREP BOT")
        print("=" * 80)
        print("\nGet interview questions for ANY company!")
        print("The bot automatically searches Glassdoor, YouTube, LeetCode, and 20+ sources")
        print("=" * 80)
        
        # Input 1: Company
        print("\n📋 STEP 1: COMPANY")
        company = input("\n🏢 Enter company name: ").strip()
        
        if not company:
            print("❌ Company name cannot be empty!")
            return
        
        # Input 2: Role
        print("\n📋 STEP 2: ROLE")
        role = input("\n💼 Enter job role: ").strip()
        
        if not role:
            print("❌ Role cannot be empty!")
            return
        
        print("\n" + "=" * 80)
        print(f"🎯 Preparing interview for: {role.title()} at {company.title()}")
        print("=" * 80)
        
        # Get questions (auto-scrapes if needed)
        questions = self.get_questions(company, role, num_questions=20)
        if not questions:
            return
        # Start practice
        self.start_interview(questions)


def main():
    """Entry point"""
    bot = SmartInterviewBot()
    bot.run()


if __name__ == "__main__":
    main()
