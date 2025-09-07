"""
🚀 AI Job Assistant Chatbot
- Interactive conversation
- Step-by-step guidance
- Smart suggestions
"""
import streamlit as st
import os
import json
import tempfile
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import pypdf
from docx import Document
import io

# Load environment variables
load_dotenv("config.env")

# Page config
st.set_page_config(
    page_title="AI Job Assistant Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Beautiful CSS for Chatbot
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    .main-header {
        font-family: 'Inter', Arial, sans-serif;
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .subtitle {
        font-family: 'Inter', Arial, sans-serif;
        font-size: 1.2rem;
        color: #4a5568;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    .chat-container {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
    }
    
    .main-content {
        color: #2d3748;
        font-family: 'Inter', Arial, sans-serif;
        font-weight: 500;
        line-height: 1.6;
    }
    
    .job-details {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        color: #2d3748;
        font-family: 'Inter', Arial, sans-serif;
        border-left: 4px solid #667eea;
    }
    
    .bot-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 20px 20px 5px 20px;
        margin: 1rem 0;
        font-family: 'Inter', Arial, sans-serif;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        max-width: 80%;
        margin-left: 0;
    }
    
    .user-message {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 20px 20px 20px 5px;
        margin: 1rem 0;
        font-family: 'Inter', Arial, sans-serif;
        box-shadow: 0 4px 15px rgba(72, 187, 120, 0.3);
        max-width: 80%;
        margin-left: auto;
        margin-right: 0;
    }
    
    .stButton > button {
        font-family: 'Inter', Arial, sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        font-size: 1.1rem;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
    }
    
    .stTextArea textarea {
        font-family: 'Inter', Arial, sans-serif;
        border: 2px solid #e2e8f0;
        border-radius: 15px;
        padding: 1rem;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    
    .stTextArea textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        outline: none;
    }
    
    .stFileUploader {
        border: 2px dashed #667eea;
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        font-family: 'Inter', Arial, sans-serif;
    }
    
    .suggestion-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 5px solid #48bb78;
        font-family: 'Inter', Arial, sans-serif;
        color: #2d3748;
        font-weight: 500;
        transition: transform 0.2s ease;
    }
    
    .suggestion-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    
    .warning-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 5px solid #ed8936;
        font-family: 'Inter', Arial, sans-serif;
        color: #2d3748;
        font-weight: 500;
        transition: transform 0.2s ease;
    }
    
    .warning-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    
    .info-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 5px solid #4299e1;
        font-family: 'Inter', Arial, sans-serif;
        color: #2d3748;
        font-weight: 500;
        transition: transform 0.2s ease;
    }
    
    .info-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    
    .skill-badge {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.4rem 0.8rem;
        border-radius: 15px;
        margin: 0.2rem;
        display: inline-block;
        font-family: 'Inter', Arial, sans-serif;
        font-size: 0.85rem;
        transition: transform 0.2s ease;
    }
    
    .skill-badge:hover {
        transform: scale(1.05);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        font-family: 'Inter', Arial, sans-serif;
        margin: 1rem 0;
        transition: transform 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 30px rgba(102, 126, 234, 0.5);
    }
    
    .step-indicator {
        background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
        font-family: 'Inter', Arial, sans-serif;
    }
    
    .footer {
        font-family: 'Inter', Arial, sans-serif;
        text-align: center;
        color: #718096;
        margin-top: 3rem;
        padding: 2rem;
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border-radius: 15px;
    }
    
    .success-message {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 15px;
        font-family: 'Inter', Arial, sans-serif;
        text-align: center;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(72, 187, 120, 0.3);
    }
    
    .error-message {
        background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 15px;
        font-family: 'Inter', Arial, sans-serif;
        text-align: center;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(245, 101, 101, 0.3);
    }
    
    .progress-bar {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        height: 4px;
        border-radius: 2px;
        margin: 1rem 0;
        transition: width 0.3s ease;
    }
</style>
""", unsafe_allow_html=True)

def get_gemini_llm():
    """Initialize Gemini LLM"""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("❌ Google API key not found in config.env")
        return None
    
    try:
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.3
        )
    except Exception as e:
        st.error(f"❌ Error initializing Gemini: {e}")
        return None

def parse_pdf(file_bytes):
    """Parse PDF file"""
    try:
        pdf_reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        return f"Error parsing PDF: {e}"

def parse_docx(file_bytes):
    """Parse DOCX file"""
    try:
        doc = Document(io.BytesIO(file_bytes))
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text.strip()
    except Exception as e:
        return f"Error parsing DOCX: {e}"

def analyze_job_description(llm, jd_text):
    """Analyze job description with AI"""
    prompt = f"""
    Analyze this job description and extract key information. Return ONLY a valid JSON object with no additional text.
    
    Job Description:
    {jd_text}
    
    Required JSON format:
    {{
        "title": "Job title here",
        "company": "Company name or N/A",
        "location": "Location or N/A", 
        "experience_level": "Experience level or N/A",
        "required_skills": ["skill1", "skill2", "skill3"],
        "responsibilities": ["responsibility1", "responsibility2"],
        "qualifications": ["qualification1", "qualification2"]
    }}
    
    IMPORTANT: Return ONLY the JSON object, no explanations or additional text.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        
        # Try to extract JSON if there's extra text
        if content.startswith('```json'):
            content = content.replace('```json', '').replace('```', '').strip()
        elif content.startswith('```'):
            content = content.replace('```', '').strip()
        
        return json.loads(content)
    except json.JSONDecodeError as e:
        return {"error": f"JSON parsing failed: {e}. Raw response: {response.content if 'response' in locals() else 'No response'}"}
    except Exception as e:
        return {"error": f"Analysis failed: {e}"}

def analyze_resume(llm, resume_text):
    """Analyze resume with AI"""
    prompt = f"""
    Analyze this resume and extract key information. Return ONLY a valid JSON object with no additional text.
    
    Resume:
    {resume_text}
    
    Required JSON format:
    {{
        "name": "Candidate name or N/A",
        "email": "Email address or N/A",
        "phone": "Phone number or N/A",
        "skills": ["skill1", "skill2", "skill3"],
        "experience": ["experience1", "experience2"],
        "education": ["education1", "education2"],
        "summary": "Professional summary or N/A"
    }}
    
    IMPORTANT: Return ONLY the JSON object, no explanations or additional text.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        
        # Try to extract JSON if there's extra text
        if content.startswith('```json'):
            content = content.replace('```json', '').replace('```', '').strip()
        elif content.startswith('```'):
            content = content.replace('```', '').strip()
        
        return json.loads(content)
    except json.JSONDecodeError as e:
        return {"error": f"JSON parsing failed: {e}. Raw response: {response.content if 'response' in locals() else 'No response'}"}
    except Exception as e:
        return {"error": f"Analysis failed: {e}"}

def get_suggestions(llm, job_data, resume_data):
    """Get improvement suggestions"""
    prompt = f"""
    Compare this job description with the resume and provide specific suggestions. Return ONLY a valid JSON object with no additional text.
    
    Job Description:
    {json.dumps(job_data, indent=2)}
    
    Resume:
    {json.dumps(resume_data, indent=2)}
    
    Required JSON format:
    {{
        "fit_score": 75,
        "strengths": ["strength1", "strength2", "strength3"],
        "gaps": ["gap1", "gap2", "gap3"],
        "recommendations": ["recommendation1", "recommendation2", "recommendation3"],
        "missing_keywords": ["keyword1", "keyword2", "keyword3"]
    }}
    
    IMPORTANT: Return ONLY the JSON object, no explanations or additional text.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        
        # Try to extract JSON if there's extra text
        if content.startswith('```json'):
            content = content.replace('```json', '').replace('```', '').strip()
        elif content.startswith('```'):
            content = content.replace('```', '').strip()
        
        return json.loads(content)
    except json.JSONDecodeError as e:
        return {"error": f"JSON parsing failed: {e}. Raw response: {response.content if 'response' in locals() else 'No response'}"}
    except Exception as e:
        return {"error": f"Analysis failed: {e}"}

def main():
    # Initialize session state
    if 'step' not in st.session_state:
        st.session_state.step = 1
    if 'job_data' not in st.session_state:
        st.session_state.job_data = None
    if 'resume_data' not in st.session_state:
        st.session_state.resume_data = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AI Job Assistant Chatbot</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Let me help you optimize your resume for any job!</p>', unsafe_allow_html=True)
    
    # Progress bar
    progress = st.session_state.step / 4
    st.markdown(f'<div class="progress-bar" style="width: {progress * 100}%"></div>', unsafe_allow_html=True)
    
    # Initialize Gemini
    llm = get_gemini_llm()
    if not llm:
        st.stop()
    
    # Chat Container
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    
    # Step 1: Welcome and Job Description
    if st.session_state.step == 1:
        st.markdown(f"""
        <div class="bot-message">
            👋 Hello! I'm your AI Job Assistant. I'll help you optimize your resume for any job position.
            <br><br>
            <strong>Step 1:</strong> Please paste the job description you're interested in below.
        </div>
        """, unsafe_allow_html=True)
        
        job_text = st.text_area(
            "Paste the job description here:",
            height=200,
            placeholder="Copy and paste the complete job description...",
            key="job_input"
        )
        
        if st.button("📋 Analyze Job Description", type="primary"):
            if job_text:
                with st.spinner("🤖 Analyzing job description..."):
                    job_data = analyze_job_description(llm, job_text)
                    
                    if "error" not in job_data:
                        st.session_state.job_data = job_data
                        st.session_state.step = 2
                        st.rerun()
                    else:
                        st.error(f"❌ {job_data['error']}")
            else:
                st.warning("⚠️ Please paste a job description first")
    
    # Step 2: Resume Upload
    elif st.session_state.step == 2:
        st.markdown(f"""
        <div class="bot-message">
            ✅ Great! I've analyzed the job description for <strong>{st.session_state.job_data.get('title', 'this position')}</strong>.
            <br><br>
            <strong>Step 2:</strong> Now please upload your resume (PDF or DOCX format).
        </div>
        """, unsafe_allow_html=True)
        
        # Show job details
        st.markdown(f"""
        <div class="job-details">
            <h4>📋 Job Details</h4>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                <div><strong>Position:</strong> {st.session_state.job_data.get('title', 'N/A')}</div>
                <div><strong>Company:</strong> {st.session_state.job_data.get('company', 'N/A')}</div>
                <div><strong>Location:</strong> {st.session_state.job_data.get('location', 'N/A')}</div>
                <div><strong>Experience:</strong> {st.session_state.job_data.get('experience_level', 'N/A')}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Upload your resume:",
            type=['pdf', 'docx'],
            key="resume_upload"
        )
        
        if uploaded_file is not None:
            st.write(f"📁 File: {uploaded_file.name}")
            
            if st.button("📤 Parse Resume", type="primary"):
                with st.spinner("🤖 Parsing your resume..."):
                    file_bytes = uploaded_file.getvalue()
                    
                    if uploaded_file.name.lower().endswith('.pdf'):
                        resume_text = parse_pdf(file_bytes)
                    elif uploaded_file.name.lower().endswith('.docx'):
                        resume_text = parse_docx(file_bytes)
                    else:
                        st.error("❌ Unsupported file format")
                        st.stop()
                    
                    if resume_text and not resume_text.startswith("Error"):
                        resume_data = analyze_resume(llm, resume_text)
                        
                        if "error" not in resume_data:
                            st.session_state.resume_data = resume_data
                            st.session_state.step = 3
                            st.rerun()
                        else:
                            st.error(f"❌ {resume_data['error']}")
                    else:
                        st.error(f"❌ Could not parse resume: {resume_text}")
    
    # Step 3: Analysis and Suggestions
    elif st.session_state.step == 3:
        st.markdown(f"""
        <div class="bot-message">
            ✅ Perfect! I've analyzed your resume for <strong>{st.session_state.resume_data.get('name', 'you')}</strong>.
            <br><br>
            <strong>Step 3:</strong> Now let me compare your resume with the job requirements and provide personalized suggestions.
        </div>
        """, unsafe_allow_html=True)
        
        # Show resume summary
        st.markdown(f"""
        <div class="job-details">
            <h4>👤 Resume Summary</h4>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                <div><strong>Name:</strong> {st.session_state.resume_data.get('name', 'N/A')}</div>
                <div><strong>Email:</strong> {st.session_state.resume_data.get('email', 'N/A')}</div>
                <div><strong>Phone:</strong> {st.session_state.resume_data.get('phone', 'N/A')}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🔍 Get My Analysis", type="primary"):
            with st.spinner("🤖 Analyzing your fit for this job..."):
                suggestions = get_suggestions(llm, st.session_state.job_data, st.session_state.resume_data)
                
                if "error" not in suggestions:
                    st.session_state.step = 4
                    st.session_state.suggestions = suggestions
                    st.rerun()
                else:
                    st.error(f"❌ {suggestions['error']}")
    
    # Step 4: Results
    elif st.session_state.step == 4:
        suggestions = st.session_state.suggestions
        
        st.markdown(f"""
        <div class="bot-message">
            🎉 Analysis Complete! Here's your personalized report for the <strong>{st.session_state.job_data.get('title', 'position')}</strong> role.
        </div>
        """, unsafe_allow_html=True)
        
        # Fit Score
        fit_score = suggestions.get("fit_score", 0)
        if isinstance(fit_score, (int, float)):
            st.markdown(f"""
            <div class="metric-card">
                <h2>Your Job Fit Score</h2>
                <h1>{fit_score}%</h1>
            </div>
            """, unsafe_allow_html=True)
            
            if fit_score >= 80:
                st.success("🎉 Excellent match! You're perfect for this job!")
            elif fit_score >= 60:
                st.info("👍 Good match! Some improvements needed.")
            else:
                st.warning("⚠️ Moderate match. Skills need improvement.")
        
        # Strengths
        if "strengths" in suggestions and suggestions["strengths"]:
            st.subheader("💪 Your Strengths")
            for strength in suggestions["strengths"]:
                st.markdown(f"""
                <div class="suggestion-card">
                    ✅ {strength}
                </div>
                """, unsafe_allow_html=True)
        
        # Areas to improve
        if "gaps" in suggestions and suggestions["gaps"]:
            st.subheader("📈 Areas for Improvement")
            for gap in suggestions["gaps"]:
                st.markdown(f"""
                <div class="warning-card">
                    ⚠️ {gap}
                </div>
                """, unsafe_allow_html=True)
        
        # Recommendations
        if "recommendations" in suggestions and suggestions["recommendations"]:
            st.subheader("🎯 Specific Recommendations")
            for rec in suggestions["recommendations"]:
                st.markdown(f"""
                <div class="info-card">
                    💡 {rec}
                </div>
                """, unsafe_allow_html=True)
        
        # Missing keywords
        if "missing_keywords" in suggestions and suggestions["missing_keywords"]:
            st.subheader("🔑 Missing Keywords (Add to Resume)")
            for keyword in suggestions["missing_keywords"]:
                st.markdown(f'<span class="skill-badge">{keyword}</span>', unsafe_allow_html=True)
        
        # Reset button
        st.markdown("---")
        if st.button("🔄 Analyze Another Job", type="primary"):
            st.session_state.step = 1
            st.session_state.job_data = None
            st.session_state.resume_data = None
            st.session_state.suggestions = None
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown('<div class="footer">Made with ❤️ using Google Gemini and Streamlit</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()