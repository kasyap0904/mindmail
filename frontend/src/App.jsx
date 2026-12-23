
import { useState, useEffect } from "react";
import {
  BrainCircuit,
  Mail,
  AlertTriangle,
  Search,
  Send,
  LoaderCircle,
  CheckCircle,
  Network,
  Inbox,
  RefreshCw,
  ExternalLink
} from "lucide-react";

import "./App.css";

const API = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

// ========================================
// AI ANALYSIS REPORT COMPONENT
// ========================================

function AnalysisReport({ result }) {
  if (!result) return null;

  const entities = result.entities || {};
  const urgency = result.urgency || {};
  const classification = result.classification || {};
  const routing = result.routing || {};
  const reasons = urgency.reasons || [];
  const relatedEmails = result.related_emails || [];

  return (
    <div className="report">

      <div className="result-card">
        <small>EMAIL CATEGORY</small>
        <h3>{classification.category || "Unclassified"}</h3>
        <p>
          Classification confidence:{" "}
          {Number(classification.confidence || 0).toFixed(2)}%
        </p>
      </div>

      <div className="result-card">
        <small>URGENCY ANALYSIS</small>

        <h3 className={`urgency ${String(urgency.level || "").toLowerCase()}`}>
          <AlertTriangle size={19} />
          {urgency.level || "Unknown"}
        </h3>

        <h2>{urgency.score ?? 0}/100</h2>

        <div className="progress">
          <div
            style={{
              width: `${Math.min(100, Math.max(0, Number(urgency.score) || 0))}%`
            }}
          />
        </div>

        <h4>Why this urgency?</h4>

        {reasons.length === 0 ? (
          <p>No specific urgency reasons identified.</p>
        ) : (
          reasons.map((reason, index) => (
            <p key={index}>
              +{reason.points} – {reason.reason}
            </p>
          ))
        )}
      </div>

      <div className="result-card">
        <small>EXTRACTED INFORMATION</small>

        <p>Person: {entities.person_name || "Not identified"}</p>

        <p>
          Dates: {(entities.dates || []).join(", ") || "None"}
        </p>

        <p>
          References:{" "}
          {(entities.reference_numbers || []).join(", ") || "None"}
        </p>

        <p>
          Requested actions:{" "}
          {(entities.requested_actions || []).join(", ") || "None"}
        </p>
      </div>

      <div className="result-card">
        <small>SMART ROUTING</small>
        <h3>{routing.department || "Not assigned"}</h3>
        <p>{routing.action || "No recommended action available."}</p>
      </div>

      <div className="result-card">
        <small>RELATED EMAILS</small>

        {relatedEmails.length === 0 ? (
          <p>No related emails found.</p>
        ) : (
          relatedEmails.map((email, index) => (
            <p key={email.email_id || index}>
              <Network size={15} />
              {" "}{email.subject || email.email_id}
              {" "}({email.similarity})
            </p>
          ))
        )}
      </div>

      <div className="success-message">
        <CheckCircle size={18} />
        Analysis completed. Review recommendations before routing.
      </div>

    </div>
  );
}

// ========================================
// MAIN APP COMPONENT
// ========================================

function App() {

  // MANUAL EMAIL STATES

  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // GMAIL DASHBOARD STATES

  const [gmailEmails, setGmailEmails] = useState([]);
  const [selectedEmailId, setSelectedEmailId] = useState("");
  const [gmailLoading, setGmailLoading] = useState(false);
  const [isGmailConnected, setIsGmailConnected] = useState(false);
  const [gmailError, setGmailError] = useState("");

  // CHECK GMAIL CONNECTION AFTER OAUTH REDIRECT

  useEffect(() => {
    checkConnectionFromURL();
  }, []);

  // READ CONNECTION STATUS FROM URL

  function checkConnectionFromURL() {
    const params = new URLSearchParams(window.location.search);

    if (params.get("gmail_connected") === "true") {
      setIsGmailConnected(true);

      window.history.replaceState(
        {},
        document.title,
        window.location.pathname
      );
    }
  }

  // SELECTED GMAIL EMAIL

  const selectedEmail = gmailEmails.find(
    (email) => email.id === selectedEmailId
  );

  // CONNECT GMAIL

  function connectGmail() {
    window.location.href = `${API}/auth/gmail`;
  }

  // MANUAL EMAIL ANALYSIS

  async function analyzeEmail(e) {
    e.preventDefault();

    setLoading(true);
    setResult(null);
    setError("");

    try {
      const response = await fetch(`${API}/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ subject, body })
      });

      if (!response.ok) {
        throw new Error("Email analysis failed");
      }

      const data = await response.json();
      setResult(data);

    } catch (err) {
      setError(
        "Unable to connect to MailMind AI backend. Check whether FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  }

  // FETCH AND ANALYZE GMAIL EMAILS

  async function analyzeGmail() {
    setGmailLoading(true);
    setGmailError("");
    setGmailEmails([]);
    setSelectedEmailId("");

    try {
      const response = await fetch(
        `${API}/gmail/analyze?max_results=10`
      );

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || "Gmail analysis failed");
      }

      const data = await response.json();

      setGmailEmails(data.emails || []);

      if (data.emails && data.emails.length > 0) {
        setSelectedEmailId(data.emails[0].id);
      }

    } catch (err) {
      setGmailError(
        err.message ||
        "Unable to fetch Gmail messages. Check your Gmail connection and backend."
      );
    } finally {
      setGmailLoading(false);
    }
  }

  // LOAD DEMO EMAIL

  function loadDemo() {
    setSubject("Urgent payment not received");

    setBody(
      "Hello, my name is Rahul Kumar. I made a payment on 20 December 2026. My transaction ID is TXN98765. Please verify the payment immediately and send confirmation today."
    );

    setResult(null);
    setError("");
  }

  // COUNT EMAIL PRIORITIES

  const priorityCount = (level) =>
    gmailEmails.filter(
      (email) =>
        email.urgency?.level?.toLowerCase() === level.toLowerCase()
    ).length;

  // ========================================
  // DASHBOARD UI
  // ========================================

  return (
    <div className="app">

      <header className="navbar">
        <div className="brand">
          <BrainCircuit size={30} />
          <span>MailMind AI</span>
        </div>

        <span className="status">
          <span className="dot"></span>
          AI System Online
        </span>
      </header>

      <main className="container">

        <section className="hero">
          <span className="eyebrow">
            INTELLIGENT EMAIL MANAGEMENT
          </span>

          <h1>
            From Inbox Chaos to
            <span> Intelligent Action.</span>
          </h1>

          <p>
            Analyze, classify, prioritize and route incoming emails using AI.
          </p>
        </section>

        {/* GMAIL DASHBOARD */}

        <section className="gmail-section">

          <div className="gmail-heading">

            <div>
              <h2>
                <Inbox size={23} /> Gmail Intelligence Dashboard
              </h2>

              <p>
                Connect your Gmail account and let MailMind AI analyze your inbox.
              </p>
            </div>

            <div className="gmail-actions">

              <button
                className="connect-btn"
                onClick={connectGmail}
                disabled={isGmailConnected}
              >
                {isGmailConnected ? (
                  <>
                    <CheckCircle size={17} />
                    Gmail Connected
                  </>
                ) : (
                  <>
                    <ExternalLink size={17} />
                    Connect Gmail
                  </>
                )}
              </button>

              <button
                className="fetch-btn"
                onClick={analyzeGmail}
                disabled={gmailLoading}
              >
                {gmailLoading ? (
                  <LoaderCircle className="spin" size={17} />
                ) : (
                  <RefreshCw size={17} />
                )}

                {gmailLoading ? "Analyzing..." : "Fetch & Analyze"}
              </button>

            </div>
          </div>

          {gmailError && (
            <p className="error">{gmailError}</p>
          )}

          {gmailEmails.length > 0 && (
            <>

              {/* PRIORITY STATISTICS */}

              <div className="stats-grid">

                <div className="stat-card">
                  <span>Total Emails</span>
                  <strong>{gmailEmails.length}</strong>
                </div>

                <div className="stat-card critical-stat">
                  <span>Critical</span>
                  <strong>{priorityCount("Critical")}</strong>
                </div>

                <div className="stat-card high-stat">
                  <span>High</span>
                  <strong>{priorityCount("High")}</strong>
                </div>

                <div className="stat-card medium-stat">
                  <span>Medium</span>
                  <strong>{priorityCount("Medium")}</strong>
                </div>

                <div className="stat-card low-stat">
                  <span>Low</span>
                  <strong>{priorityCount("Low")}</strong>
                </div>

              </div>

              {/* GMAIL LAYOUT */}

              <div className="gmail-layout">

                {/* EMAIL INBOX */}

                <div className="inbox-panel">

                  <h3>
                    <Mail size={19} /> Analyzed Emails
                  </h3>

                  {gmailEmails.map((email) => (

                    <button
                      key={email.id}
                      className={`email-item ${
                        selectedEmailId === email.id ? "selected" : ""
                      }`}
                      onClick={() => setSelectedEmailId(email.id)}
                    >

                      <div className="email-item-top">

                        <span
                          className={`priority-tag ${
                            (email.urgency?.level || "low").toLowerCase()
                          }`}
                        >
                          {email.urgency?.level || "Unknown"}
                        </span>

                        <span className="email-score">
                          {email.urgency?.score ?? 0}/100
                        </span>

                      </div>

                      <strong>
                        {email.subject || "(No subject)"}
                      </strong>

                      <span className="email-sender">
                        {email.from || "Unknown sender"}
                      </span>

                      <span className="email-snippet">
                        {email.snippet || email.body?.slice(0, 100)}
                      </span>

                    </button>

                  ))}

                </div>

                {/* SELECTED EMAIL DETAILS */}

                <div className="email-detail">

                  {selectedEmail ? (

                    <>

                      <div className="detail-header">

                        <small>SELECTED EMAIL</small>

                        <h2>
                          {selectedEmail.subject || "(No subject)"}
                        </h2>

                        <p>
                          From: {selectedEmail.from || "Unknown"}
                        </p>

                        <p>
                          Date: {selectedEmail.date || "Not available"}
                        </p>

                      </div>

                      <div className="email-body">

                        <h4>Email Content</h4>

                        <p>
                          {selectedEmail.body ||
                            selectedEmail.snippet ||
                            "No readable content."}
                        </p>

                      </div>

                      <h3 className="report-heading">
                        <BrainCircuit size={20} />
                        AI Intelligence Report
                      </h3>

                      <AnalysisReport result={selectedEmail} />

                    </>

                  ) : (

                    <div className="empty">
                      <Search size={40} />
                      <h3>Select an email</h3>
                      <p>Choose an email to view its AI analysis.</p>
                    </div>

                  )}

                </div>

              </div>

            </>
          )}

          {!gmailLoading &&
            gmailEmails.length === 0 &&
            !gmailError && (

              <div className="empty gmail-empty">
                <Inbox size={42} />
                <h3>Your Gmail dashboard is ready</h3>
                <p>
                  Connect Gmail, then fetch and analyze your emails.
                </p>
              </div>

            )}

        </section>

        {/* MANUAL EMAIL ANALYSIS */}

        <section className="workspace">

          <div className="panel">

            <h2>
              <Mail size={21} />
              Analyze an Email Manually
            </h2>

            <form onSubmit={analyzeEmail}>

              <label>Email Subject</label>

              <input
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                placeholder="Enter email subject..."
                required
              />

              <label>Email Content</label>

              <textarea
                rows="8"
                value={body}
                onChange={(e) => setBody(e.target.value)}
                placeholder="Paste your email here..."
                required
              />

              <button type="submit" disabled={loading}>
                {loading ? (
                  <LoaderCircle className="spin" />
                ) : (
                  <Send size={18} />
                )}

                {loading ? "Analyzing..." : "Analyze Email"}
              </button>

              <button
                type="button"
                className="demo"
                onClick={loadDemo}
              >
                Load Demo Email
              </button>

            </form>

            {error && <p className="error">{error}</p>}

          </div>

          {/* MANUAL ANALYSIS REPORT */}

          <div className="panel results">

            <h2>
              <BrainCircuit size={22} />
              Manual Email Report
            </h2>

            {!result && !loading && (

              <div className="empty">
                <Search size={42} />
                <h3>Waiting for email</h3>
                <p>Submit an email to see the AI analysis.</p>
              </div>

            )}

            {loading && (

              <div className="empty">
                <LoaderCircle className="spin" size={40} />
                <h3>AI is analyzing your email...</h3>
              </div>

            )}

            {result && <AnalysisReport result={result} />}

          </div>

        </section>

        <footer>
          MailMind AI | Intelligent Email Intelligence Platform
        </footer>

      </main>

    </div>
  );
}

export default App;
