from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import anthropic
import os
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
CORS(app)
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
@app.route("/")
def index():
    return render_template("index.html")
@app.route("/optimize", methods=["POST"])
def optimize():
    data = request.json
    resume = data.get("resume", "")
    job_description = data.get("job_description", "")
    if not resume or not job_description:
        return jsonify({"error": "Please provide both a resume and job description."}), 400
    prompt = f"""You are an expert resume coach and ATS optimization specialist.
A user has provided their resume and a job description they want to apply for.

Your response must contain exactly two sections divided by the marker ===RESUME_HTML===

SECTION 1 (before the marker) — plain text analysis:
ORIGINAL RESUME SCORE: X/100
PROJECTED SCORE AFTER OPTIMIZATION: X/100

MISSING KEYWORDS (from original resume):
- keyword 1
- keyword 2
- keyword 3
- keyword 4
- keyword 5

TOP 3 IMPROVEMENTS:
1. improvement 1
2. improvement 2
3. improvement 3

===RESUME_HTML===
SECTION 2 (after the marker) — output ONLY a single HTML <div> with ALL styles inline.
Rewrite the full resume using this exact structure and styling. Black-and-white professional layout, serif font, clean section headers with ruled lines, no colour:

<div style="font-family: Georgia, 'Times New Roman', serif; max-width: 800px; margin: 0 auto; padding: 48px 56px; color: #000; line-height: 1.5; font-size: 13px;">

  <div style="text-align: center; margin-bottom: 22px; padding-bottom: 14px; border-bottom: 2px solid #000;">
    <h1 style="font-size: 26px; font-weight: bold; margin: 0 0 6px 0; letter-spacing: 2px; text-transform: uppercase;">[CANDIDATE NAME]</h1>
    <p style="margin: 0; font-size: 12px; color: #333;">[email] &nbsp;|&nbsp; [phone] &nbsp;|&nbsp; [city, state] &nbsp;|&nbsp; [linkedin/portfolio if present]</p>
  </div>

  <div class="resume-entry" style="margin-bottom: 20px; page-break-inside: avoid;">
    <h2 style="font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: 2px; border-bottom: 1.5px solid #000; padding-bottom: 3px; margin: 0 0 9px 0;">Professional Summary</h2>
    <p style="margin: 0;">[2–3 sentence tailored summary]</p>
  </div>

  <div style="margin-bottom: 20px;">
    <h2 style="font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: 2px; border-bottom: 1.5px solid #000; padding-bottom: 3px; margin: 0 0 12px 0;">Experience</h2>

    <div class="resume-entry" style="margin-bottom: 14px; page-break-inside: avoid;">
      <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 1px;">
        <strong style="font-size: 13px;">[Job Title]</strong>
        <span style="font-size: 12px; color: #444;">[Month Year] – [Month Year or Present]</span>
      </div>
      <div style="font-size: 12px; color: #555; font-style: italic; margin-bottom: 6px;">[Company Name] &mdash; [City, State]</div>
      <ul style="margin: 0; padding-left: 18px;">
        <li style="margin-bottom: 4px;">[Strong action-verb achievement bullet with metric]</li>
        <li style="margin-bottom: 4px;">[Strong action-verb achievement bullet with metric]</li>
      </ul>
    </div>
  </div>

  <div class="resume-entry" style="margin-bottom: 20px; page-break-inside: avoid;">
    <h2 style="font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: 2px; border-bottom: 1.5px solid #000; padding-bottom: 3px; margin: 0 0 9px 0;">Education</h2>
    <div style="display: flex; justify-content: space-between; align-items: baseline;">
      <div>
        <strong style="font-size: 13px;">[Degree, Field of Study]</strong>
        <div style="font-size: 12px; color: #555; font-style: italic;">[University Name]</div>
      </div>
      <span style="font-size: 12px; color: #444;">[Year]</span>
    </div>
  </div>

  <div class="resume-entry" style="margin-bottom: 20px; page-break-inside: avoid;">
    <h2 style="font-size: 11px; font-weight: bold; text-transform: uppercase; letter-spacing: 2px; border-bottom: 1.5px solid #000; padding-bottom: 3px; margin: 0 0 9px 0;">Skills</h2>
    <p style="margin: 0;">[Grouped or comma-separated skills incorporating missing keywords]</p>
  </div>

</div>

Use only inline styles. Reproduce every job, degree, and detail from the original resume — do not invent or omit content. Add more experience blocks or sections (Certifications, Projects, etc.) following the same styling pattern if the original resume contains them — each individual entry div must include class="resume-entry" and style="page-break-inside: avoid;" so it is never split across PDF pages. Incorporate the missing keywords naturally.

Resume:
{resume}

Job Description:
{job_description}
"""
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = message.content[0].text
    separator = "===RESUME_HTML==="
    if separator in raw:
        parts = raw.split(separator, 1)
        analysis = parts[0].strip()
        resume_html = parts[1].strip()
    else:
        analysis = raw.strip()
        resume_html = ""
    return jsonify({"analysis": analysis, "resume_html": resume_html})
if __name__ == "__main__":
    app.run(debug=True)
