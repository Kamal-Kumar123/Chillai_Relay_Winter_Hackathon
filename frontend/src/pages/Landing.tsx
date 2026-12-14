import { Link } from 'react-router-dom';
import { Snowflake, Shield, Brain, Zap, Users, ArrowRight, Package, Cloud, Truck } from 'lucide-react';

export default function Landing() {
  return (
    <div className="min-h-screen bg-navy">
      {/* Hero */}
      <div className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-glacier/5 via-transparent to-teal/5" />
        <div className="max-w-6xl mx-auto px-6 py-20 relative">
          <nav className="flex items-center justify-between mb-20">
            <div className="flex items-center gap-2">
              <Snowflake className="w-8 h-8 text-glacier" />
              <span className="text-xl font-bold text-glacier">Chillai Relay</span>
            </div>
            <Link to="/login" className="btn-primary">Enter Dashboard</Link>
          </nav>

          <div className="text-center max-w-3xl mx-auto">
            <h1 className="text-5xl md:text-6xl font-extrabold mb-6 leading-tight">
              <span className="text-glacier">Intelligent</span> Winter Relief<br />
              <span className="text-teal">Orchestration</span> System
            </h1>
            <p className="text-xl text-gray-400 mb-8 leading-relaxed">
              Every donation matters. Every hour of cold matters more.<br />
              Connecting donors, NGOs, shelters, and volunteers with AI-powered logistics for Kashmir's harshest winters.
            </p>
            <div className="flex gap-4 justify-center">
              <Link to="/login" className="btn-primary flex items-center gap-2 text-lg px-6 py-3">
                Get Started <ArrowRight className="w-5 h-5" />
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Problem */}
      <section className="max-w-6xl mx-auto px-6 py-16">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">The Winter Relief Challenge</h2>
          <p className="text-gray-400 max-w-2xl mx-auto">
            During Chillai Kalan (the harshest 40 days of winter in Kashmir), temperatures drop below -10°C. 
            Thousands of families need blankets, jackets, and winter essentials. But traditional relief 
            distribution is fragmented, slow, and often inequitable.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          <div className="card text-center">
            <Package className="w-10 h-10 text-warning mx-auto mb-4" />
            <h3 className="font-semibold mb-2">Fragmented Supply</h3>
            <p className="text-sm text-gray-400">Donations scattered across centres with no unified view of available resources or matching needs.</p>
          </div>
          <div className="card text-center">
            <Cloud className="w-10 h-10 text-critical mx-auto mb-4" />
            <h3 className="font-semibold mb-2">Weather Disruption</h3>
            <p className="text-sm text-gray-400">Severe snowfall blocks roads and delays deliveries when supplies are needed most urgently.</p>
          </div>
          <div className="card text-center">
            <Truck className="w-10 h-10 text-glacier mx-auto mb-4" />
            <h3 className="font-semibold mb-2">Delivery Gaps</h3>
            <p className="text-sm text-gray-400">Without coordination, duplicate deliveries waste resources while some areas receive nothing.</p>
          </div>
        </div>
      </section>

      {/* Four Innovations */}
      <section className="max-w-6xl mx-auto px-6 py-16">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">Four Core Innovations</h2>
        </div>
        <div className="grid md:grid-cols-2 gap-6">
          {[
            { icon: Brain, title: 'AI-Powered Needs Extraction', desc: 'Natural language processing for Hindi, English, and Hinglish relief requests. The AI understands "5 bachon ke liye jackets chahiye" and extracts structured requirements.', color: 'text-glacier' },
            { icon: Package, title: 'Complete Winter Kit Optimization', desc: 'Intelligent matching of compatible inventory items to assemble complete winter kits (blanket + jacket + socks), prioritizing vulnerable populations.', color: 'text-teal' },
            { icon: Shield, title: 'Atomic Transaction Safety', desc: 'DynamoDB transactions ensure no duplicate reservations, conflicting volunteer claims, or partial inventory mutations. Every operation is consistent.', color: 'text-success' },
            { icon: Cloud, title: 'Weather-Aware Replanning', desc: 'Real-time weather intelligence triggers dynamic replanning when severe snowfall threatens pending deliveries. Coordinator approval required.', color: 'text-warning' },
          ].map((item) => (
            <div key={item.title} className="card">
              <item.icon className={`w-8 h-8 ${item.color} mb-3`} />
              <h3 className="text-lg font-semibold mb-2">{item.title}</h3>
              <p className="text-sm text-gray-400">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-6xl mx-auto px-6 py-16 text-center">
        <h2 className="text-3xl font-bold mb-4">Ready to Make a Difference?</h2>
        <p className="text-gray-400 mb-8">Built by Team Code Warriors for a warmer tomorrow.</p>
        <Link to="/login" className="btn-primary text-lg px-8 py-3">Enter the Platform</Link>
      </section>

      <footer className="border-t border-gray-800 py-8 text-center text-sm text-gray-500">
        <p>Chillai Relay — Team Code Warriors — Winter Hacks 2026</p>
        <p className="mt-1">Initial target region: Kashmir, India. All organizations are fictional demonstration entities.</p>
      </footer>
    </div>
  );
}
