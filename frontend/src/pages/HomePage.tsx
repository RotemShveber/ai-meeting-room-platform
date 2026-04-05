import { useNavigate } from 'react-router-dom';
import { Calendar, MessageSquare, Building2, Sparkles } from 'lucide-react';
import { motion } from 'framer-motion';
import { Card } from '../components';

const HomePage = () => {
  const navigate = useNavigate();

  const features = [
    {
      icon: <Calendar className="w-12 h-12" />,
      title: 'Meeting Room Booking',
      description: 'Book meeting rooms with real-time availability checking and conflict detection',
      color: 'from-ios-blue to-ios-lightBlue',
      action: () => navigate('/booking'),
    },
    {
      icon: <MessageSquare className="w-12 h-12" />,
      title: 'AI Document Assistant',
      description: 'Ask questions about technical documentation using advanced RAG technology',
      color: 'from-ios-purple to-ios-pink',
      action: () => navigate('/chatbot'),
    },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-ios-gray-50 to-ios-gray-100">
      {/* Hero Section */}
      <div className="relative overflow-hidden bg-gradient-to-br from-ios-blue to-ios-purple text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <div className="flex items-center justify-center mb-6">
              <Building2 className="w-16 h-16 mr-4" />
              <Sparkles className="w-8 h-8" />
            </div>
            <h1 className="text-5xl md:text-6xl font-bold mb-6">
              AI Meeting Room Platform
            </h1>
            <p className="text-xl md:text-2xl text-white/90 max-w-3xl mx-auto mb-8">
              Experience the future of workplace AI with intelligent meeting room management
              and document assistance
            </p>
            <div className="flex items-center justify-center gap-2 text-white/75">
              <span className="px-3 py-1 bg-white/20 rounded-full text-sm">MCP Server</span>
              <span className="px-3 py-1 bg-white/20 rounded-full text-sm">RAG Pipeline</span>
              <span className="px-3 py-1 bg-white/20 rounded-full text-sm">AI Agents</span>
            </div>
          </motion.div>
        </div>

        {/* Wave decoration */}
        <div className="absolute bottom-0 left-0 right-0">
          <svg viewBox="0 0 1440 120" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path
              d="M0 120L60 105C120 90 240 60 360 45C480 30 600 30 720 37.5C840 45 960 60 1080 67.5C1200 75 1320 75 1380 75L1440 75V120H1380C1320 120 1200 120 1080 120C960 120 840 120 720 120C600 120 480 120 360 120C240 120 120 120 60 120H0Z"
              fill="#F2F2F7"
            />
          </svg>
        </div>
      </div>

      {/* Features Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid md:grid-cols-2 gap-8">
          {features.map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
            >
              <Card
                padding="lg"
                hover
                onClick={feature.action}
                className="h-full cursor-pointer group"
              >
                <div className={`inline-flex p-4 rounded-2xl bg-gradient-to-br ${feature.color} text-white mb-6 group-hover:scale-110 transition-transform duration-200`}>
                  {feature.icon}
                </div>
                <h3 className="text-2xl font-semibold text-ios-gray-900 mb-3">
                  {feature.title}
                </h3>
                <p className="text-ios-gray-600 text-lg leading-relaxed">
                  {feature.description}
                </p>
                <div className="mt-6 flex items-center text-ios-blue font-medium group-hover:translate-x-2 transition-transform duration-200">
                  Get Started
                  <svg className="w-5 h-5 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              </Card>
            </motion.div>
          ))}
        </div>

        {/* Stats Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="mt-16"
        >
          <Card padding="lg">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
              <div>
                <div className="text-4xl font-bold text-ios-blue mb-2">10+</div>
                <div className="text-ios-gray-600">Meeting Rooms</div>
              </div>
              <div>
                <div className="text-4xl font-bold text-ios-purple mb-2">3</div>
                <div className="text-ios-gray-600">AI Documents</div>
              </div>
              <div>
                <div className="text-4xl font-bold text-ios-green mb-2">Real-time</div>
                <div className="text-ios-gray-600">Availability</div>
              </div>
              <div>
                <div className="text-4xl font-bold text-ios-orange mb-2">Hybrid</div>
                <div className="text-ios-gray-600">RAG Search</div>
              </div>
            </div>
          </Card>
        </motion.div>

        {/* Technology Stack */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mt-16"
        >
          <h2 className="text-3xl font-bold text-center text-ios-gray-900 mb-8">
            Built with Modern AI Technologies
          </h2>
          <Card padding="lg">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              {['FastMCP', 'Anthropic Claude', 'ChromaDB', 'React + TypeScript'].map((tech, i) => (
                <div key={i} className="text-center p-4 bg-ios-gray-50 rounded-ios">
                  <div className="font-semibold text-ios-gray-900">{tech}</div>
                </div>
              ))}
            </div>
          </Card>
        </motion.div>
      </div>

      {/* Footer */}
      <div className="bg-white border-t border-ios-gray-200 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center text-ios-gray-600">
            <p className="mb-2">
              Built for <span className="font-semibold text-ios-blue">Siemens AI Engineer</span> Position Interview
            </p>
            <p className="text-sm">April 2026 • Professional AI Integration Platform</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
