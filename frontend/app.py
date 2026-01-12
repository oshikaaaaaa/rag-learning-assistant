"""
RAG Learning Assistant - Streamlit Frontend
Upload documents, chat with AI, and generate quizzes with document selection
"""

import streamlit as st
import requests
from datetime import datetime
import time

# Configuration
API_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="RAG Learning Assistant",
    page_icon="🧠",
    layout="wide"
)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'quiz_questions' not in st.session_state:
    st.session_state.quiz_questions = []
if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = {}
if 'quiz_submitted' not in st.session_state:
    st.session_state.quiz_submitted = False
if 'documents' not in st.session_state:
    st.session_state.documents = []
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = 'upload'
if 'selected_docs_chat' not in st.session_state:
    st.session_state.selected_docs_chat = []
if 'selected_docs_quiz' not in st.session_state:
    st.session_state.selected_docs_quiz = []


def load_documents():
    """Load documents from API"""
    try:
        response = requests.get(f"{API_URL}/documents")
        if response.status_code == 200:
            st.session_state.documents = response.json()
    except:
        pass


def get_stats():
    """Get system statistics"""
    try:
        response = requests.get(f"{API_URL}/stats")
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None


# Header
st.title("🧠 RAG Learning Assistant")
st.markdown("Upload documents, chat with AI, and generate interactive quizzes")

# Sidebar
with st.sidebar:
    st.header("📊 System Info")
    
    stats = get_stats()
    if stats:
        st.metric("Documents", stats.get('total_documents', 0))
        st.metric("Chunks Indexed", stats.get('total_chunks', 0))
        
        if stats.get('storage_enabled'):
            st.success("💾 Persistent Storage: Enabled")
            st.caption(f"Path: {stats.get('storage_path', 'N/A')}")
        
        st.info(f"**LLM:** {stats.get('llm_model', 'N/A')}\n\n**Embeddings:** {stats.get('embedding_model', 'N/A')}")
    
    st.markdown("---")
    st.header("📚 Uploaded Documents")
    
    load_documents()
    
    if st.session_state.documents:
        for doc in st.session_state.documents:
            with st.expander(f"📄 {doc['filename']}", expanded=False):
                st.write(f"**Chunks:** {doc['num_chunks']}")
                st.write(f"**Size:** {doc['size'] / 1024:.1f} KB")
                st.write(f"**Uploaded:** {doc['upload_date'][:10]}")
                
                if st.button(f"Delete", key=f"del_{doc['filename']}"):
                    try:
                        response = requests.delete(f"{API_URL}/documents/{doc['filename']}")
                        if response.status_code == 200:
                            st.success("Document deleted!")
                            time.sleep(1)
                            st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    else:
        st.info("No documents uploaded yet")

# MODIFY the navigation section to add "Progress" button

st.markdown("### Navigation")
col1, col2, col3, col4, col5 = st.columns(5)  # CHANGE: 4 to 5 columns

with col1:
    if st.button("📤 Upload", use_container_width=True, type="primary" if st.session_state.active_tab == 'upload' else "secondary"):
        st.session_state.active_tab = 'upload'
        st.rerun()

with col2:
    if st.button("💬 Chat", use_container_width=True, type="primary" if st.session_state.active_tab == 'chat' else "secondary"):
        st.session_state.active_tab = 'chat'
        st.rerun()

with col3:
    if st.button("📝 Quiz", use_container_width=True, type="primary" if st.session_state.active_tab == 'quiz' else "secondary"):
        st.session_state.active_tab = 'quiz'
        st.rerun()

with col4:
    if st.button("📊 Progress", use_container_width=True, type="primary" if st.session_state.active_tab == 'progress' else "secondary"):  # NEW
        st.session_state.active_tab = 'progress'
        st.rerun()

with col5:  # CHANGED from col4
    if st.button("📈 Analytics", use_container_width=True, type="primary" if st.session_state.active_tab == 'analytics' else "secondary"):
        st.session_state.active_tab = 'analytics'
        st.rerun()

st.markdown("---")

# Content based on active tab
if st.session_state.active_tab == 'upload':
    st.header("📤 Upload Documents")
    st.write("Upload PDF or TXT files to build your knowledge base. Documents are saved permanently!")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['pdf', 'txt'],
        help="Upload PDF or TXT documents"
    )
    
    if uploaded_file:
        if st.button("Upload & Process", type="primary"):
            with st.spinner("Processing document..."):
                try:
                    files = {'file': (uploaded_file.name, uploaded_file, uploaded_file.type)}
                    response = requests.post(f"{API_URL}/documents/upload", files=files)
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"✅ Document uploaded and saved successfully!")
                        st.info(f"**Chunks created:** {result['chunks_created']}\n\n**Total documents:** {result['total_documents']}\n\n**Persistent:** {result.get('persistent', False)}")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error(f"Upload failed: {response.text}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    st.markdown("---")
    st.subheader("💡 Tips")
    st.markdown("""
    - 💾 Documents are **permanently stored** - they'll be available when you restart
    - Upload clear, well-formatted documents for best results
    - PDFs and text files are supported
    - Documents are automatically chunked and indexed
    - Upload multiple documents to build a comprehensive knowledge base
    """)

elif st.session_state.active_tab == 'chat':
    st.header("💬 Chat with Your Documents")
    
    if not st.session_state.documents:
        st.warning("⚠️ Please upload documents first to start chatting!")
    else:
        # Document selection for chat
        st.subheader("📚 Select Documents for Chat")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            doc_options = [doc['filename'] for doc in st.session_state.documents]
            
            selected = st.multiselect(
                "Choose documents (leave empty for all)",
                options=doc_options,
                default=st.session_state.selected_docs_chat,
                help="Select specific documents or leave empty to search all documents"
            )
            st.session_state.selected_docs_chat = selected
        
        with col2:
            if selected:
                st.metric("Selected", len(selected))
            else:
                st.metric("Mode", "All Docs")
        
        if selected:
            st.info(f"📖 Chatting with: {', '.join(selected)}")
        else:
            st.info("📖 Chatting with: All documents")
        
        st.markdown("---")
        
        # Display chat history
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.chat_history:
                if msg['role'] == 'user':
                    with st.chat_message("user"):
                        st.write(msg['content'])
                else:
                    with st.chat_message("assistant"):
                        st.write(msg['content'])
                        if 'sources' in msg and msg['sources']:
                            st.caption(f"📚 Sources: {', '.join(msg['sources'])}")
        
        # Clear chat button
        if st.session_state.chat_history:
            if st.button("🗑️ Clear Chat History"):
                st.session_state.chat_history = []
                st.rerun()

# Chat input MUST be outside any container/tab
if st.session_state.active_tab == 'chat' and st.session_state.documents:
    user_message = st.chat_input("Ask a question about your documents...")
    
    if user_message:
        # Add user message to history
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now()
        })
        
        # Get AI response
        with st.spinner("Thinking..."):
            try:
                payload = {'message': user_message}
                if st.session_state.selected_docs_chat:
                    payload['selected_documents'] = st.session_state.selected_docs_chat
                
                response = requests.post(
                    f"{API_URL}/chat",
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': result['response'],
                        'sources': result.get('sources', []),
                        'timestamp': datetime.now()
                    })
                    st.rerun()
                elif response.status_code == 400:
                    error_detail = response.json().get('detail', 'Bad request')
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': f"⚠️ Error: {error_detail}",
                        'timestamp': datetime.now()
                    })
                    st.rerun()
                else:
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': f"❌ Failed to get response. Status code: {response.status_code}",
                        'timestamp': datetime.now()
                    })
                    st.rerun()
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to backend. Make sure the backend is running on http://localhost:8000")
            except requests.exceptions.Timeout:
                st.error("⏱️ Request timed out. Please try again.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

if st.session_state.active_tab == 'quiz':
    st.header("📝 Generate Quiz")
    
    if not st.session_state.documents:
        st.warning("⚠️ Please upload documents first to generate quizzes!")
    else:
        # Document selection for quiz
        st.subheader("📚 Select Documents for Quiz")
        
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            doc_options = [doc['filename'] for doc in st.session_state.documents]
            
            selected = st.multiselect(
                "Choose documents (leave empty for all)",
                options=doc_options,
                default=st.session_state.selected_docs_quiz,
                help="Select specific documents or leave empty to use all documents"
            )
            st.session_state.selected_docs_quiz = selected
        
        with col2:
            num_questions = st.slider(
                "Number of questions",
                min_value=3,
                max_value=10,
                value=5
            )
        
        with col3:
            if st.button("Generate Quiz", type="primary"):
                with st.spinner("Generating quiz questions..."):
                    try:
                        payload = {'num_questions': num_questions}
                        if st.session_state.selected_docs_quiz:
                            payload['selected_documents'] = st.session_state.selected_docs_quiz
                        
                        response = requests.post(
                            f"{API_URL}/quiz/generate-quiz",
                            json=payload
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.quiz_questions = result['questions']
                            st.session_state.quiz_answers = {}
                            st.session_state.quiz_submitted = False
                            st.success(f"✅ Generated {len(result['questions'])} questions!")
                            st.rerun()
                        else:
                            st.error("Failed to generate quiz")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
        
        if selected:
            st.info(f"📖 Quiz from: {', '.join(selected)}")
        else:
            st.info("📖 Quiz from: All documents")
        
        st.markdown("---")
        
        # Display quiz
        if st.session_state.quiz_questions:
            if not st.session_state.quiz_submitted:
                st.subheader("📝 Answer the Questions")
                
                for i, q in enumerate(st.session_state.quiz_questions):
                    st.markdown(f"**Question {i+1}:** {q['question']}")
                    
                    answer = st.radio(
                        f"Select your answer:",
                        options=q['options'],
                        key=f"q_{i}",
                        index=None
                    )
                    
                    if answer:
                        st.session_state.quiz_answers[i] = q['options'].index(answer)
                    
                    st.markdown("---")
                
                # Submit button
                if len(st.session_state.quiz_answers) == len(st.session_state.quiz_questions):
                    if st.button("Submit Quiz", type="primary"):
                        # Submit to backend for tracking
                        try:
                            import uuid
                            quiz_id = str(uuid.uuid4())
                            
                            payload = {
                                "quiz_id": quiz_id,
                                "selected_documents": st.session_state.selected_docs_quiz,
                                "questions": [q for q in st.session_state.quiz_questions],
                                "user_answers": [st.session_state.quiz_answers[i] for i in range(len(st.session_state.quiz_questions))]
                            }

                            response = requests.post(f"{API_URL}/quiz/submit", json=payload)

                            if response.status_code == 200:
                                st.session_state.quiz_submitted = True
                                st.rerun()
                        except Exception as e:
                            st.error(f"Error submitting quiz: {str(e)}")
                            st.session_state.quiz_submitted = True
                            st.rerun()
                else:
                    st.info(f"Answer {len(st.session_state.quiz_questions) - len(st.session_state.quiz_answers)} more question(s) to submit")
            
            else:
                # Show results
                st.subheader("📊 Quiz Results")
                
                correct_count = 0
                for i, q in enumerate(st.session_state.quiz_questions):
                    user_answer = st.session_state.quiz_answers.get(i)
                    is_correct = user_answer == q['correct_answer']
                    
                    if is_correct:
                        correct_count += 1
                        st.success(f"✅ Question {i+1}: Correct!")
                    else:
                        st.error(f"❌ Question {i+1}: Incorrect")
                    
                    st.write(f"**Q:** {q['question']}")
                    st.write(f"**Your answer:** {q['options'][user_answer]}")
                    st.write(f"**Correct answer:** {q['options'][q['correct_answer']]}")
                    st.markdown("---")
                
                # Score
                score_percentage = (correct_count / len(st.session_state.quiz_questions)) * 100
                
                st.metric(
                    "Final Score",
                    f"{correct_count}/{len(st.session_state.quiz_questions)}",
                    f"{score_percentage:.1f}%"
                )
                
                # Progress bar
                st.progress(score_percentage / 100)
                
                # Retry button
                if st.button("Generate New Quiz"):
                    st.session_state.quiz_questions = []
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.rerun()


# ADD this NEW section before the analytics tab

elif st.session_state.active_tab == 'progress':
    st.header("📊 Learning Progress Tracker")
    
    try:
        response = requests.get(f"{API_URL}/progress")
        
        if response.status_code == 200:
            progress = response.json()
            
            # Overview metrics
            st.subheader("📈 Overall Performance")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Quizzes Taken", progress['total_quizzes'])
            with col2:
                st.metric("Questions Attempted", progress['total_questions'])
            with col3:
                st.metric("Correct Answers", progress['correct_answers'])
            with col4:
                accuracy = progress['overall_accuracy']
                st.metric("Overall Accuracy", f"{accuracy:.1f}%")
            
            # Progress bar
            st.progress(accuracy / 100)
            
            st.markdown("---")
            
            # Create sub-tabs for different sections
            tab1, tab2, tab3, tab4 = st.tabs([
                "📉 Weak Areas", 
                "❌ Wrong Questions",
                "🔄 Review Topics",
                "📜 Quiz History"
            ])
            
            # Tab 1: Weak Areas
            with tab1:
                st.subheader("📉 Topics Needing Improvement")
                
                weak_topics = progress.get('weak_topics', {})
                if weak_topics:
                    st.warning(f"You have {len(weak_topics)} weak topic(s) (< 70% accuracy)")
                    
                    for topic, acc in sorted(weak_topics.items(), key=lambda x: x[1]):
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"**{topic}**")
                            st.progress(acc / 100)
                        with col2:
                            st.metric("Accuracy", f"{acc:.1f}%")
                    
                    st.markdown("---")
                    st.info("💡 **Tip**: Generate more quizzes from these topics to improve!")
                else:
                    st.success("🎉 Great job! No weak topics found (all > 70%)")
                
                # All topic performance
                st.subheader("📚 All Topics Performance")
                topic_perf = progress.get('topic_performance', {})
                
                if topic_perf:
                    for topic, perf in topic_perf.items():
                        if perf['total'] > 0:
                            topic_acc = (perf['correct'] / perf['total'] * 100)
                            
                            col1, col2, col3 = st.columns([2, 1, 1])
                            with col1:
                                st.write(f"**{topic}**")
                            with col2:
                                st.write(f"{perf['correct']}/{perf['total']} correct")
                            with col3:
                                color = "🟢" if topic_acc >= 70 else "🔴"
                                st.write(f"{color} {topic_acc:.1f}%")
            
            # Tab 2: Wrong Questions
            with tab2:
                st.subheader("❌ Questions You Got Wrong")
                
                wrong_questions = progress.get('wrong_questions', [])
                unretaken = [q for q in wrong_questions if not q.get('retaken', False)]
                
                if unretaken:
                    st.warning(f"You have {len(unretaken)} question(s) to review")
                    
                    for i, q in enumerate(unretaken):
                        with st.expander(f"Question {i+1} - {q['topic']}", expanded=False):
                            st.write(f"**Q:** {q['question']}")
                            st.write(f"**Your answer:** {q['options'][q['user_answer']]} ❌")
                            st.write(f"**Correct answer:** {q['options'][q['correct_answer']]} ✅")
                            st.caption(f"Attempted: {q['timestamp'][:10]}")
                            
                            if st.button(f"Mark as Reviewed", key=f"mark_{i}"):
                                try:
                                    idx = wrong_questions.index(q)
                                    requests.post(f"{API_URL}/progress/mark-retaken/{idx}")
                                    st.success("Marked as reviewed!")
                                    time.sleep(1)
                                    st.rerun()
                                except:
                                    st.error("Error marking as reviewed")
                else:
                    st.success("🎉 No wrong questions to review!")
            
            # Tab 3: Review Topics
            with tab3:
                st.subheader("🔄 Recommended Review Topics")
                
                weak_topics = progress.get('weak_topics', {})
                if weak_topics:
                    st.write("Focus on these topics to improve your overall score:")
                    
                    for i, (topic, acc) in enumerate(sorted(weak_topics.items(), key=lambda x: x[1])[:5], 1):
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"{i}. **{topic}** ({acc:.1f}% accuracy)")
                        with col2:
                            if st.button("📝 Quiz", key=f"review_quiz_{i}"):
                                st.session_state.active_tab = 'quiz'
                                st.session_state.selected_docs_quiz = [topic]
                                st.rerun()
                    
                    st.markdown("---")
                    st.info("💡 Click the **Quiz** button to practice these topics")
                else:
                    st.success("All topics are performing well!")
                
                # Suggest revisiting old quizzes
                recent = progress.get('recent_attempts', [])
                if len(recent) >= 3:
                    st.subheader("📅 Suggested Revision Schedule")
                    
                    oldest_attempt = recent[0]
                    st.write(f"**Last quiz from**: {oldest_attempt.get('selected_documents', ['Unknown'])[0]}")
                    st.write(f"**Score**: {oldest_attempt['score']}/{oldest_attempt['total']} ({oldest_attempt['percentage']:.1f}%)")
                    st.info("💡 Consider retaking this quiz to reinforce learning")
            
            # Tab 4: Quiz History
            with tab4:
                st.subheader("📜 Quiz Attempt History")
                
                recent = progress.get('recent_attempts', [])
                if recent:
                    for i, attempt in enumerate(reversed(recent), 1):
                        docs = ', '.join(attempt.get('selected_documents', ['All']))
                        score = attempt['score']
                        total = attempt['total']
                        perc = attempt['percentage']
                        timestamp = attempt['timestamp'][:16].replace('T', ' ')
                        
                        col1, col2, col3 = st.columns([2, 1, 1])
                        with col1:
                            st.write(f"**{i}.** {docs}")
                            st.caption(timestamp)
                        with col2:
                            st.write(f"{score}/{total}")
                        with col3:
                            color = "🟢" if perc >= 70 else "🔴"
                            st.write(f"{color} {perc:.1f}%")
                        
                        st.markdown("---")
                else:
                    st.info("No quiz attempts yet. Take your first quiz!")
        else:
            st.error("Failed to load progress data")
            
    except Exception as e:
        st.error(f"Error loading progress: {str(e)}")
elif st.session_state.active_tab == 'analytics':
    st.header("📈 Analytics Dashboard")
    
    stats = get_stats()
    
    if stats:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Documents",
                stats.get('total_documents', 0),
                help="Number of uploaded documents"
            )
        
        with col2:
            st.metric(
                "Total Chunks",
                stats.get('total_chunks', 0),
                help="Number of indexed text chunks"
            )
        
        with col3:
            st.metric(
                "Chat Messages",
                len(st.session_state.chat_history),
                help="Number of chat interactions"
            )
        
        with col4:
            storage_status = "✅ Enabled" if stats.get('storage_enabled') else "❌ Disabled"
            st.metric(
                "Storage",
                storage_status,
                help="Persistent storage status"
            )
        
        st.markdown("---")
        
        # Document breakdown
        if st.session_state.documents:
            st.subheader("📚 Document Breakdown")
            
            for doc in st.session_state.documents:
                st.write(f"**{doc['filename']}**")
                st.progress(doc['num_chunks'] / max([d['num_chunks'] for d in st.session_state.documents]))
                st.caption(f"{doc['num_chunks']} chunks | {doc['size'] / 1024:.1f} KB | Uploaded: {doc['upload_date'][:10]}")
        
        st.markdown("---")
        
        # System info
        st.subheader("⚙️ System Configuration")
        st.code(f"""
LLM Model: {stats.get('llm_model', 'N/A')}
Embedding Model: {stats.get('embedding_model', 'N/A')}
Vector DB: FAISS
Index Size: {stats.get('index_size', 0)} vectors
Storage Path: {stats.get('storage_path', 'N/A')}
Persistent Storage: {stats.get('storage_enabled', False)}
        """)
    else:
        st.warning("Unable to load statistics. Make sure the backend is running.")

# Footer
st.markdown("---")
st.caption("🧠 RAG Learning Assistant v2.0 | Built with FastAPI, FAISS & Gemini | 💾 Persistent Storage Enabled")