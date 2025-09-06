import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Link, useNavigate, useParams } from "react-router-dom";
import axios from "axios";
import ReactMarkdown from 'react-markdown';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Main Layout Component
const Layout = ({ children }) => {
  return (
    <div className="min-h-screen bg-gradient-dark">
      <nav className="bg-gray-800 shadow-lg rounded-2xl mx-4 mt-4 px-6 py-4 border border-gray-600">
        <div className="flex items-center justify-between">
          <Link to="/" className="text-2xl font-bold text-white flex items-center gap-2">
            <div className="w-8 h-8 bg-secondary rounded-full flex items-center justify-center">
              <span className="text-background font-bold">A</span>
            </div>
            <span className="text-cream">Agent</span><span className="text-secondary">Verse</span>
          </Link>
          <div className="flex gap-4">
            <Link to="/agents" className="text-gray-300 hover:text-secondary transition-colors px-4 py-2 rounded-xl hover:bg-hover">
              Agent Library
            </Link>
            <Link to="/builder" className="btn-primary px-6 py-2 rounded-xl font-medium shadow-soft">
              Build Agent
            </Link>
          </div>
        </div>
      </nav>
      <main className="container mx-auto px-4 py-8">
        {children}
      </main>
    </div>
  );
};

// Home Page
const Home = () => {
  const [stats, setStats] = useState({ agents: 0, conversations: 0 });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/agents`);
      setStats({ agents: response.data.length, conversations: 0 });
    } catch (error) {
      console.error("Error fetching stats:", error);
    }
  };

  return (
    <div className="text-center">
      {/* Hero Section */}
      <div className="bg-gray-800 rounded-2xl shadow-lg p-12 mb-12 border border-gray-600">
        <h1 className="text-6xl font-bold text-white mb-6">
          Turn Ideas into <span className="text-cream">AI Agents</span>
        </h1>
        <p className="text-xl text-gray-300 mb-8 max-w-3xl mx-auto">
          Create custom AI agents with just a description. No coding required. 
          Let your agents collaborate, learn, and evolve in the AgentVerse ecosystem.
        </p>
        <div className="flex gap-4 justify-center">
          <Link to="/builder" className="btn-primary px-8 py-4 rounded-2xl text-lg font-medium shadow-soft">
            Build Your First Agent
          </Link>
          <Link to="/agents" className="btn-secondary px-8 py-4 rounded-2xl text-lg font-medium shadow-soft">
            Explore Agents
          </Link>
        </div>
      </div>

      {/* Stats Section */}
      <div className="grid md:grid-cols-3 gap-8 mb-12">
        <div className="card rounded-2xl shadow-soft p-8">
          <div className="text-4xl font-bold text-success mb-2">{stats.agents}</div>
          <div className="text-gray-300">Active Agents</div>
        </div>
        <div className="card rounded-2xl shadow-soft p-8">
          <div className="text-4xl font-bold text-secondary mb-2">5</div>
          <div className="text-gray-300">Agent Categories</div>
        </div>
        <div className="card rounded-2xl shadow-soft p-8">
          <div className="text-4xl font-bold text-cream mb-2">∞</div>
          <div className="text-gray-300">Possibilities</div>
        </div>
      </div>

      {/* Features Grid */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
        <div className="card rounded-2xl shadow-soft p-8 text-left transition-shadow">
          <div className="w-12 h-12 bg-success rounded-xl flex items-center justify-center mb-4">
            <span className="text-background text-xl">🧠</span>
          </div>
          <h3 className="text-xl font-bold text-white mb-3">AI-Powered Builder</h3>
          <p className="text-gray-300">Describe your idea in plain English. Our AI creates a fully functional agent with personality and goals.</p>
        </div>
        <div className="card rounded-2xl shadow-soft p-8 text-left transition-shadow">
          <div className="w-12 h-12 bg-secondary rounded-xl flex items-center justify-center mb-4">
            <span className="text-background text-xl">🤝</span>
          </div>
          <h3 className="text-xl font-bold text-white mb-3">Agent Collaboration</h3>
          <p className="text-gray-300">Agents can work together, share knowledge, and complete complex tasks through coordination.</p>
        </div>
        <div className="card rounded-2xl shadow-soft p-8 text-left transition-shadow">
          <div className="w-12 h-12 bg-accent rounded-xl flex items-center justify-center mb-4">
            <span className="text-cream text-xl">📚</span>
          </div>
          <h3 className="text-xl font-bold text-white mb-3">Rich Library</h3>
          <p className="text-gray-300">Access pre-built agents for travel, education, productivity, and more. Customize them to your needs.</p>
        </div>
      </div>
    </div>
  );
};

// Agent Library Page
const AgentLibrary = () => {
  const [agents, setAgents] = useState([]);
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAgents();
  }, [filter]);

  const fetchAgents = async () => {
    try {
      setLoading(true);
      const params = filter === "all" ? {} : { prebuilt_only: filter === "prebuilt" };
      const response = await axios.get(`${API}/agents`, { params });
      setAgents(response.data);
    } catch (error) {
      console.error("Error fetching agents:", error);
    } finally {
      setLoading(false);
    }
  };

  const categoryColors = {
    travel: "category-travel",
    education: "category-education",
    productivity: "category-productivity",
    business: "category-business",
    personal: "category-personal",
    general: "category-general"
  };

  return (
    <div>
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold text-white mb-4">Agent Library</h1>
        <p className="text-xl text-gray-300 mb-8">Discover and interact with AI agents built for every purpose</p>
        
        {/* Filter Buttons */}
        <div className="flex justify-center gap-4 mb-8">
          <button
            onClick={() => setFilter("all")}
            className={`px-6 py-3 rounded-xl font-medium transition-colors ${
              filter === "all" ? "bg-primary text-white" : "card text-gray-300 hover:text-white hover:bg-hover"
            }`}
          >
            All Agents
          </button>
          <button
            onClick={() => setFilter("prebuilt")}
            className={`px-6 py-3 rounded-xl font-medium transition-colors ${
              filter === "prebuilt" ? "bg-primary text-white" : "card text-gray-300 hover:text-white hover:bg-hover"
            }`}
          >
            Pre-built
          </button>
          <button
            onClick={() => setFilter("custom")}
            className={`px-6 py-3 rounded-xl font-medium transition-colors ${
              filter === "custom" ? "bg-primary text-white" : "card text-gray-300 hover:text-white hover:bg-hover"
            }`}
          >
            Custom
          </button>
        </div>
      </div>

      {loading ? (
        <div className="text-center py-12">
          <div className="animate-spin w-12 h-12 border-4 border-secondary border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-gray-300">Loading agents...</p>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {agents.map((agent) => (
            <div key={agent.id} className="card rounded-2xl shadow-soft p-6 transition-shadow">
              <div className="flex items-start justify-between mb-4">
                <h3 className="text-xl font-bold text-white">{agent.name}</h3>
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${categoryColors[agent.category] || categoryColors.general}`}>
                  {agent.category}
                </span>
              </div>
              <p className="text-gray-300 mb-4">{agent.description}</p>
              <div className="mb-4">
                <p className="text-sm text-gray-400 mb-2">Personality:</p>
                <p className="text-sm bg-hover rounded-lg p-2 text-gray-300">{agent.personality}</p>
              </div>
              <div className="flex gap-2">
                <Link
                  to={`/chat/${agent.id}`}
                  className="flex-1 btn-primary text-center py-2 rounded-xl font-medium"
                >
                  Chat
                </Link>
                <Link
                  to={`/agents/${agent.id}`}
                  className="px-4 py-2 btn-secondary rounded-xl"
                >
                  Details
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// Agent Builder Page
const AgentBuilder = () => {
  const [description, setDescription] = useState("");
  const [building, setBuilding] = useState(false);
  const [builtAgent, setBuiltAgent] = useState(null);
  const navigate = useNavigate();

  const buildAgent = async () => {
    if (!description.trim()) return;

    try {
      setBuilding(true);
      const response = await axios.post(`${API}/agents/build`, {
        description: description.trim(),
        creator: "user"
      });
      setBuiltAgent(response.data);
    } catch (error) {
      console.error("Error building agent:", error);
      alert("Failed to build agent. Please try again.");
    } finally {
      setBuilding(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold text-white mb-4">AI Agent Builder</h1>
        <p className="text-xl text-gray-300">Describe your idea and watch it become a functional AI agent</p>
      </div>

      {!builtAgent ? (
        <div className="card rounded-2xl shadow-soft p-8">
          <div className="mb-8">
            <label className="block text-lg font-medium text-white mb-4">
              Describe your AI agent idea:
            </label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="I want an AI agent that helps me plan healthy meals for the week, suggests recipes based on my dietary preferences, and creates shopping lists..."
              className="w-full h-40 p-4 bg-hover border border-gray-700 rounded-xl focus:ring-2 focus:ring-secondary focus:border-transparent resize-none text-gray-300 placeholder-gray-400"
              disabled={building}
            />
          </div>

          <div className="text-center">
            <button
              onClick={buildAgent}
              disabled={!description.trim() || building}
              className="btn-primary px-8 py-4 rounded-2xl text-lg font-medium shadow-soft disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {building ? (
                <span className="flex items-center gap-2">
                  <div className="animate-spin w-5 h-5 border-2 border-background border-t-transparent rounded-full"></div>
                  Building Agent...
                </span>
              ) : (
                "Build My Agent"
              )}
            </button>
          </div>

          {/* Example Ideas */}
          <div className="mt-12 border-t border-gray-700 pt-8">
            <h3 className="text-lg font-medium text-white mb-4">Need inspiration? Try these ideas:</h3>
            <div className="grid md:grid-cols-2 gap-4">
              {[
                "A fitness coach that creates personalized workout plans",
                "A creative writing assistant for storytelling",
                "A language tutor for practicing conversations",
                "A financial advisor for budgeting and investing"
              ].map((idea, index) => (
                <button
                  key={index}
                  onClick={() => setDescription(idea)}
                  className="text-left p-4 bg-hover rounded-xl hover:bg-primary hover:text-white transition-colors text-gray-300"
                >
                  {idea}
                </button>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div className="card rounded-2xl shadow-soft p-8">
          <div className="text-center mb-8">
            <div className="w-16 h-16 bg-success rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-background text-2xl">✓</span>
            </div>
            <h2 className="text-2xl font-bold text-white mb-2">Agent Created Successfully!</h2>
            <p className="text-gray-300">Your new AI agent is ready to help</p>
          </div>

          <div className="bg-hover rounded-xl p-6 mb-8 border border-gray-700">
            <h3 className="text-xl font-bold text-white mb-3">{builtAgent.name}</h3>
            <p className="text-gray-300 mb-4">{builtAgent.description}</p>
            <div className="grid md:grid-cols-2 gap-6">
              <div>
                <h4 className="font-medium text-white mb-2">Personality:</h4>
                <p className="text-sm text-gray-300">{builtAgent.personality}</p>
              </div>
              <div>
                <h4 className="font-medium text-white mb-2">Goals:</h4>
                <ul className="text-sm text-gray-300">
                  {builtAgent.goals.map((goal, index) => (
                    <li key={index} className="mb-1">• {goal}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          <div className="flex gap-4 justify-center">
            <button
              onClick={() => navigate(`/chat/${builtAgent.id}`)}
              className="btn-primary px-6 py-3 rounded-xl font-medium"
            >
              Start Chatting
            </button>
            <button
              onClick={() => {
                setBuiltAgent(null);
                setDescription("");
              }}
              className="btn-secondary px-6 py-3 rounded-xl font-medium"
            >
              Build Another
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

// Chat Interface
const ChatInterface = () => {
  const { agentId } = useParams();
  const [agent, setAgent] = useState(null);
  const [messages, setMessages] = useState([]);
  const [currentMessage, setCurrentMessage] = useState("");
  const [sending, setSending] = useState(false);
  const [sessionId] = useState(() => `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`);

  useEffect(() => {
    fetchAgent();
  }, [agentId]);

  const fetchAgent = async () => {
    try {
      const response = await axios.get(`${API}/agents/${agentId}`);
      setAgent(response.data);
    } catch (error) {
      console.error("Error fetching agent:", error);
    }
  };

  const sendMessage = async () => {
    if (!currentMessage.trim() || sending) return;

    const userMessage = { role: "user", content: currentMessage, timestamp: new Date() };
    setMessages(prev => [...prev, userMessage]);
    setCurrentMessage("");
    setSending(true);

    try {
      const response = await axios.post(`${API}/agents/${agentId}/chat`, {
        message: currentMessage,
        session_id: sessionId
      });

      const agentMessage = {
        role: "assistant",
        content: response.data.response,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, agentMessage]);
    } catch (error) {
      console.error("Error sending message:", error);
      const errorMessage = {
        role: "assistant",
        content: "Sorry, I'm having trouble responding right now. Please try again.",
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setSending(false);
    }
  };

  if (!agent) {
    return (
      <div className="text-center py-12">
        <div className="animate-spin w-12 h-12 border-4 border-secondary border-t-transparent rounded-full mx-auto mb-4"></div>
        <p className="text-gray-300">Loading agent...</p>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Agent Header */}
      <div className="card rounded-2xl shadow-soft p-6 mb-6">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 bg-secondary rounded-full flex items-center justify-center">
            <span className="text-background font-bold text-lg">{agent.name[0]}</span>
          </div>
          <div>
            <h1 className="text-2xl font-bold text-white">{agent.name}</h1>
            <p className="text-gray-300">{agent.description}</p>
          </div>
        </div>
      </div>

      {/* Chat Messages */}
      <div className="card rounded-2xl shadow-soft p-6 mb-6 h-96 overflow-y-auto border border-gray-700">
        {messages.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <p className="mb-2">Start a conversation with {agent.name}!</p>
            <p className="text-sm">This agent is ready to help with: {agent.goals.join(", ")}</p>
          </div>
        ) : (
          <div className="space-y-4">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-xs lg:max-w-md px-4 py-2 rounded-2xl ${
                    message.role === "user"
                      ? "bg-success text-background"
                      : "bg-hover text-gray-300 border border-gray-700"
                  }`}
                >
                  {message.role === "assistant" ? (
                    <div className="markdown-content">
                      <ReactMarkdown>{message.content}</ReactMarkdown>
                    </div>
                  ) : (
                    <p>{message.content}</p>
                  )}
                </div>
              </div>
            ))}
            {sending && (
              <div className="flex justify-start">
                <div className="bg-hover text-gray-300 px-4 py-2 rounded-2xl border border-gray-700">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-secondary rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-secondary rounded-full animate-bounce" style={{ animationDelay: "0.1s" }}></div>
                    <div className="w-2 h-2 bg-secondary rounded-full animate-bounce" style={{ animationDelay: "0.2s" }}></div>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Message Input */}
      <div className="card rounded-2xl shadow-soft p-4 border border-gray-700">
        <div className="flex gap-4">
          <input
            type="text"
            value={currentMessage}
            onChange={(e) => setCurrentMessage(e.target.value)}
            onKeyPress={(e) => e.key === "Enter" && sendMessage()}
            placeholder={`Message ${agent.name}...`}
            className="flex-1 p-3 bg-hover border border-gray-700 rounded-xl focus:ring-2 focus:ring-secondary focus:border-transparent text-gray-300 placeholder-gray-400"
            disabled={sending}
          />
          <button
            onClick={sendMessage}
            disabled={!currentMessage.trim() || sending}
            className="btn-primary px-6 py-3 rounded-xl font-medium disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
};

// Main App Component
function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/agents" element={<AgentLibrary />} />
            <Route path="/builder" element={<AgentBuilder />} />
            <Route path="/chat/:agentId" element={<ChatInterface />} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </div>
  );
}

export default App;