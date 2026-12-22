
import { useState } from "react";
import {
  BrainCircuit,
  Mail,
  AlertTriangle,
  Search,
  Send,
  LoaderCircle,
  CheckCircle,
  Network,
  ArrowRight
} from "lucide-react";

import "./App.css";

function App() {

  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function analyzeEmail(e) {

    e.preventDefault();

    setLoading(true);
    setResult(null);
    setError("");

    try {

      const response = await fetch(
        "http://127.0.0.1:8000/analyze",
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json"
          },

          body: JSON.stringify({
            subject,
            body
          })
        }
      );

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

  function loadDemo() {

    setSubject("Urgent payment not received");

    setBody(
      "Hello, my name is Rahul Kumar. I made a payment on 20 December 2026. My transaction ID is TXN98765. Please verify the payment immediately and send confirmation today."
    );

    setResult(null);
    setError("");
  }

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
            Analyze, classify, prioritize and route
            incoming emails using AI.
          </p>

        </section>

        <section className="workspace">

          <div className="panel">

            <h2>
              <Mail size={21} />
              Analyze an Email
            </h2>

            <form onSubmit={analyzeEmail}>

              <label>Email Subject</label>

              <input
                value={subject}
                onChange={(e) =>
                  setSubject(e.target.value)
                }
                placeholder="Enter email subject..."
                required
              />

              <label>Email Content</label>

              <textarea
                rows="8"
                value={body}
                onChange={(e) =>
                  setBody(e.target.value)
                }
                placeholder="Paste your email here..."
                required
              />

              <button
                type="submit"
                disabled={loading}
              >

                {loading
                  ? <LoaderCircle className="spin" />
                  : <Send size={18} />
                }

                {loading
                  ? "Analyzing..."
                  : "Analyze Email"
                }

              </button>

              <button
                type="button"
                className="demo"
                onClick={loadDemo}
              >
                Load Demo Email
              </button>

            </form>

            {error && (
              <p className="error">{error}</p>
            )}

          </div>

          <div className="panel results">

            <h2>
              <BrainCircuit size={22} />
              AI Intelligence Report
            </h2>

            {!result && !loading && (

              <div className="empty">

                <Search size={42} />

                <h3>Waiting for email</h3>

                <p>
                  Submit an email to see the AI analysis.
                </p>

              </div>

            )}

            {loading && (
              <div className="empty">
                <LoaderCircle className="spin" size={40}/>
                <h3>AI is analyzing your email...</h3>
              </div>
            )}

            {result && (

              <div className="report">

                <div className="result-card">

                  <small>EMAIL CATEGORY</small>

                  <h3>
                    {result.classification.category}
                  </h3>

                  <p>
                    Confidence:
                    {" "}
                    {result.classification.confidence}%
                  </p>

                </div>

                <div className="result-card">

                  <small>URGENCY</small>

                  <h3 className="urgency">
                    <AlertTriangle size={19}/>
                    {result.urgency.level}
                  </h3>

                  <h2>
                    {result.urgency.score}/100
                  </h2>

                  <div className="progress">
                    <div
                      style={{
                        width: `${result.urgency.score}%`
                      }}
                    />
                  </div>

                  <h4>Why this urgency?</h4>

                  {result.urgency.reasons.map(
                    (reason, index) => (

                      <p key={index}>
                        +{reason.points} – {reason.reason}
                      </p>

                    )
                  )}

                </div>

                <div className="result-card">

                  <small>EXTRACTED INFORMATION</small>

                  <p>
                    Person: {result.entities.person_name || "Not identified"}
                  </p>

                  <p>
                    Dates: {result.entities.dates.join(", ") || "None"}
                  </p>

                  <p>
                    References: {result.entities.reference_numbers.join(", ") || "None"}
                  </p>

                  <p>
                    Requested actions:
                    {" "}
                    {result.entities.requested_actions.join(", ") || "Review manually"}
                  </p>

                </div>

                <div className="result-card">

                  <small>SMART ROUTING</small>

                  <h3>
                    {result.routing.department}
                  </h3>

                  <p>
                    {result.routing.next_step}
                  </p>

                </div>

                <div className="result-card">

                  <small>RELATED EMAILS</small>

                  {result.related_emails.length === 0
                    ? <p>No related emails found.</p>
                    : result.related_emails.map(
                        (email) => (

                          <p key={email.email_id}>
                            <Network size={15}/>
                            {email.email_id} – {email.subject}
                            {" "}({email.similarity})
                          </p>

                        )
                      )
                  }

                </div>

                <div className="success-message">
                  <CheckCircle size={18}/>
                  Analysis completed. Review recommendations before routing.
                </div>

              </div>

            )}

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
