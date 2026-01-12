#  RAG Learning Assistant

A powerful AI-powered learning platform that uses Retrieval-Augmented Generation (RAG) to help students  study from their own documents. Upload PDFs or text files, chat with the content, generate quizzes, and track your learning progress.

##  Features
###  Document Management
- **Upload Multiple Documents**: Support for PDF and TXT files
- **Persistent Storage**: Documents are saved locally and persist across sessions
- **Selective Learning**: Choose specific documents to focus on during study sessions
- **Document Statistics**: View chunks, size, and upload date for each document

###  Intelligent Chat
- **Context-Aware Responses**: Ask questions and get answers based on your uploaded documents
- **Source Attribution**: See which documents were used to generate each answer
- **Document Filtering**: Chat with specific documents or all documents at once
- **Semantic Search**: Powered by FAISS vector database for accurate retrieval

### Quiz Generation
- **AI-Generated Questions**: Automatically create multiple-choice quizzes from your content
- **Customizable**: Choose the number of questions (1-20)
- **Topic-Specific**: Generate quizzes from selected documents or all documents
- **Instant Feedback**: See correct answers immediately after submission

###  Learning Analytics
- **Progress Tracking**: Monitor your overall quiz performance and accuracy
- **Weak Topics Identification**: Automatically identify topics/contents where you score below 70%
- **Question Bank**: Review all questions you answered incorrectly
- **Performance History**: Track your performance over time with detailed statistics
- **Retry Wrong Questions**: Mark questions as retaken once you've reviewed them

##  Technology Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **Google Gemini AI**: Advanced language model for chat and quiz generation
- **FAISS**: Facebook's vector similarity search library
- **Sentence Transformers**: For document embeddings (all-MiniLM-L6-v2)
- **PyPDF2**: PDF text extraction

### Frontend
-  **Streamlit**: Python-based interactive web application framework

## 📋 Prerequisites
- Python 3.8 or higher
- Google Gemini API key
- 2GB+ disk space for document storage
- Internet connection for API calls

##  Installation

### 1. Clone the Repository
```bash
git clone https://github.com/oshikaaaaaa/rag-learning-assistant.git
cd rag-learning-assistant
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```


#### Configure API Key
Replace the API key in `.env` file:
```python
GEMINI_API_KEY = "your_gemini_api_key_here"
```


#### Run the Backend
```bash
uvicorn main:app --reload
```

### 3. Frontend Setup
#### Run the Frontend
```bash
streamlit run app.py
```

The Streamlit app will open in your browser at `http://localhost:8501`


## 🎯 Usage & Demo

### Getting Started

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
streamlit run app.py
```

### 1. 📤 Upload Documents

Upload your study materials to get started. The system supports PDF and TXT files.

![Upload Documents](screenshots/upload.png)

**Steps:**
1. Click the **"📤 Upload Document"** button
2. Select your PDF or TXT file
3. Wait for processing (the system will chunk and embed your content)
4. Your document appears in the document list with statistics



---

### 2. 💬 Chat with Your Documents

Ask questions and get AI-powered answers based on your uploaded content.

![Chat Interface](screenshots/chat.png)

**Features:**
- Select specific documents or query all at once
- Get context-aware responses from Gemini AI
- See source attribution for each answer
- Conversation history is maintained


---

### 3. 📝 Generate and Take Quizzes

Test your knowledge with AI-generated multiple-choice quizzes.

![Quiz Generation](screenshots/quiz.png)

**Steps:**
1. Navigate to the **"Quiz"** tab
2. Select documents to generate questions from (or use all)
3. Choose number of questions (1-20) using the slider
4. Click **"Generate Quiz"**
5. Answer all questions
6. Submit to see results with correct answers highlighted

**Quiz Features:**
- Questions are generated based on your document content
- Multiple-choice format with 4 options
- Instant feedback after submission
- Score calculation and percentage

---

### 4. 📊 Track Your Progress

Monitor your learning journey with comprehensive analytics.

![Progress Dashboard](screenshots/progress.png)

**Metrics Displayed:**
- **Total Quizzes Taken**: Overall quiz count
- **Total Questions Answered**: Cumulative questions
- **Overall Accuracy**: Your success rate percentage
- **Weak Topics**: Topics where you score below 70%

**Review Wrong Questions:**

![Wrong Questions Bank](screenshots/wrong_questions.png)

- See all questions you answered incorrectly
- Review correct answers
- Mark questions as "retaken" after studying
- Track which topics need more attention

**Performance by Topic:**

![Topic Performance](screenshots/topic_performance.png)

- Visual breakdown of accuracy by document
- Identify your strongest and weakest subjects
- Charts powered by Plotly for interactive exploration

---

### 5. 🗂️ Document Management

Manage your uploaded documents easily from the sidebar.

![Document List](screenshots/documents.png)






# APIs

### Document Management
- `POST /upload` - Upload a new document
- `GET /documents` - List all uploaded documents
- `DELETE /documents/{filename}` - Delete a document

### Learning Features
- `POST /chat` - Chat with documents
- `POST /quiz/generate-quiz` - Generate a quiz
- `POST /quiz/submit` - Submit quiz answers
- `GET /progress` - Get learning analytics
- `POST /mark-retaken/{index}` - Mark wrong question as retaken

### System
- `GET /health` - Health check
- `GET /stats` - System statistics
- `GET /` - API information
