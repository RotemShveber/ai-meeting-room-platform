import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Send, FileText, Loader2, BookOpen } from 'lucide-react';
import { Card, Button, Input, LoadingSpinner } from '../components';
import { ragApi } from '../services/api';
import type { ChatMessage, Document } from '../types';

const ChatbotPage = () => {
  const navigate = useNavigate();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [documentsLoaded, setDocumentsLoaded] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetchDocuments();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const fetchDocuments = async () => {
    try {
      const docs = await ragApi.getDocuments();
      setDocuments(docs);
    } catch (error) {
      console.error('Error fetching documents:', error);
    }
  };

  const loadDocuments = async () => {
    try {
      setLoading(true);
      const filenames = documents.map(d => d.name);
      await ragApi.loadDocuments(filenames);
      setDocumentsLoaded(true);
      setMessages([{
        id: Date.now().toString(),
        role: 'assistant',
        content: `✓ Loaded ${filenames.length} documents successfully! You can now ask me questions about the content.`,
        timestamp: new Date(),
      }]);
    } catch (error) {
      console.error('Error loading documents:', error);
      alert('Failed to load documents');
    } finally {
      setLoading(false);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    if (!documentsLoaded) {
      alert('Please load documents first!');
      return;
    }

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await ragApi.query({
        question: input,
        top_k: 5,
        retrieval_method: 'hybrid',
      });

      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.answer,
        sources: response.sources,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error querying:', error);
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your question. Please try again.',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="min-h-screen bg-ios-gray-50 flex flex-col">
      {/* Header */}
      <div className="bg-white border-b border-ios-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button variant="secondary" onClick={() => navigate('/')}>
                <ArrowLeft className="w-5 h-5" />
              </Button>
              <div>
                <h1 className="text-3xl font-bold text-ios-gray-900">AI Document Assistant</h1>
                <p className="text-ios-gray-600 mt-1">Ask questions about technical documentation</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-4 gap-8 h-full">
          {/* Sidebar - Documents */}
          <div className="lg:col-span-1 space-y-4">
            <Card padding="lg">
              <h3 className="text-lg font-semibold text-ios-gray-900 mb-4 flex items-center gap-2">
                <FileText className="w-5 h-5" />
                Available Documents
              </h3>
              <div className="space-y-2 mb-4">
                {documents.map((doc, i) => (
                  <div key={i} className="p-3 bg-ios-gray-50 rounded-ios">
                    <div className="flex items-start gap-2">
                      <BookOpen className="w-4 h-4 text-ios-blue mt-0.5 flex-shrink-0" />
                      <div className="flex-1 min-w-0">
                        <div className="text-sm font-medium text-ios-gray-900 truncate">
                          {doc.name}
                        </div>
                        <div className="text-xs text-ios-gray-500">
                          {(doc.size / 1024).toFixed(0)} KB
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
              {!documentsLoaded && (
                <Button
                  variant="primary"
                  onClick={loadDocuments}
                  loading={loading}
                  className="w-full"
                >
                  Load Documents
                </Button>
              )}
              {documentsLoaded && (
                <div className="p-3 bg-ios-green/10 text-ios-green text-sm rounded-ios text-center">
                  ✓ Documents Loaded
                </div>
              )}
            </Card>

            {/* Sample Questions */}
            <Card padding="lg">
              <h3 className="text-sm font-semibold text-ios-gray-700 mb-3">
                Sample Questions
              </h3>
              <div className="space-y-2 text-xs text-ios-gray-600">
                <div className="p-2 bg-ios-gray-50 rounded cursor-pointer hover:bg-ios-gray-100"
                     onClick={() => setInput("What is the Model Context Protocol?")}>
                  What is MCP?
                </div>
                <div className="p-2 bg-ios-gray-50 rounded cursor-pointer hover:bg-ios-gray-100"
                     onClick={() => setInput("How does hybrid search work?")}>
                  How does hybrid search work?
                </div>
                <div className="p-2 bg-ios-gray-50 rounded cursor-pointer hover:bg-ios-gray-100"
                     onClick={() => setInput("What are AI agents?")}>
                  What are AI agents?
                </div>
              </div>
            </Card>
          </div>

          {/* Chat Area */}
          <div className="lg:col-span-3 flex flex-col">
            <Card padding="none" className="flex-1 flex flex-col h-[calc(100vh-250px)]">
              {/* Messages */}
              <div className="flex-1 overflow-y-auto p-6 space-y-4">
                {messages.length === 0 && (
                  <div className="text-center py-12">
                    <div className="text-6xl mb-4">💬</div>
                    <h3 className="text-xl font-semibold text-ios-gray-900 mb-2">
                      Start a Conversation
                    </h3>
                    <p className="text-ios-gray-600">
                      Load documents and ask questions to get started
                    </p>
                  </div>
                )}

                {messages.map((message) => (
                  <div
                    key={message.id}
                    className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-3xl px-4 py-3 rounded-2xl ${
                        message.role === 'user'
                          ? 'bg-ios-blue text-white'
                          : 'bg-ios-gray-100 text-ios-gray-900'
                      }`}
                    >
                      <div className="whitespace-pre-wrap">{message.content}</div>
                      {message.sources && message.sources.length > 0 && (
                        <div className="mt-3 pt-3 border-t border-ios-gray-200">
                          <div className="text-xs font-semibold mb-2">Sources:</div>
                          {message.sources.slice(0, 2).map((source, i) => (
                            <div key={i} className="text-xs bg-white/50 p-2 rounded mb-1">
                              📄 {source.filename}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                ))}

                {loading && (
                  <div className="flex justify-start">
                    <div className="bg-ios-gray-100 px-4 py-3 rounded-2xl">
                      <Loader2 className="w-5 h-5 animate-spin text-ios-blue" />
                    </div>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </div>

              {/* Input */}
              <div className="border-t border-ios-gray-200 p-4">
                <div className="flex gap-3">
                  <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Ask a question about the documents..."
                    className="flex-1 ios-input"
                    disabled={loading || !documentsLoaded}
                  />
                  <Button
                    variant="primary"
                    onClick={handleSend}
                    disabled={!input.trim() || loading || !documentsLoaded}
                  >
                    <Send className="w-5 h-5" />
                  </Button>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatbotPage;
