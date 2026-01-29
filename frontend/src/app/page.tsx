import { TranscriptionForm } from '@/components/features/TranscriptionForm';
import { Youtube, Instagram, Music, Facebook, Zap, Target, Globe } from 'lucide-react';

export default function Home() {
  return (
    <main className="min-h-screen relative overflow-hidden">
      {/* Dynamic background element */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[500px] bg-primary/20 blur-[120px] rounded-full pointer-events-none" />

      <div className="container mx-auto px-4 py-12 md:py-24 relative z-10">
        <div className="max-w-5xl mx-auto space-y-16">
          {/* Hero Section */}
          <div className="text-center space-y-8 animate-[float_6s_ease-in-out_infinite]">
            <div className="inline-flex items-center justify-center p-1 px-4 rounded-full glass-panel mb-4 animate-in fade-in slide-in-from-bottom-4 duration-1000">
              <span className="text-sm font-medium text-blue-300">✨ Next-Gen AI Transcription</span>
            </div>

            <h1 className="text-6xl md:text-8xl font-black tracking-tighter leading-tight">
              <span className="bg-clip-text text-transparent bg-gradient-to-r from-white via-white to-white/50">
                Turbo
              </span>
              <span className="bg-clip-text text-transparent bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 animate-pulse-glow">
                Scribe
              </span>
            </h1>

            <p className="text-xl md:text-2xl text-gray-400 max-w-2xl mx-auto font-light leading-relaxed">
              Transform social media videos into accurate text with the power of
              <span className="text-white font-medium"> OpenAI Whisper</span>.
            </p>

            <div className="flex flex-wrap items-center justify-center gap-4 text-sm font-medium text-gray-400 mt-8">
              {[
                { icon: Youtube, label: 'YouTube', color: 'text-red-500' },
                { icon: Instagram, label: 'Instagram', color: 'text-pink-500' },
                { icon: Music, label: 'TikTok', color: 'text-cyan-400' },
                { icon: Facebook, label: 'Facebook', color: 'text-blue-500' },
              ].map(({ icon: Icon, label, color }) => (
                <div key={label} className="flex items-center gap-2 px-4 py-2 rounded-lg glass-panel hover:bg-white/5 transition-colors cursor-default">
                  <Icon className={`w-5 h-5 ${color}`} />
                  <span>{label}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Main Form Section */}
          <div className="relative">
            {/* Glow effect behind form */}
            <div className="absolute inset-0 bg-gradient-to-r from-blue-500/20 via-purple-500/20 to-pink-500/20 blur-3xl transform -rotate-1" />
            <TranscriptionForm />
          </div>

          {/* Features Grid */}
          <div className="grid md:grid-cols-3 gap-6 pt-12">
            {[
              {
                icon: Zap,
                title: 'Lightning Fast',
                desc: 'Get your transcription in seconds with optimized processing.',
                gradient: 'from-orange-500 to-yellow-500'
              },
              {
                icon: Target,
                title: '99% Accuracy',
                desc: 'Powered by the state-of-the-art OpenAI Whisper model.',
                gradient: 'from-blue-500 to-cyan-500'
              },
              {
                icon: Globe,
                title: 'Multi-Language',
                desc: 'Seamlessly supports English and Thai with auto-detection.',
                gradient: 'from-pink-500 to-purple-500'
              },
            ].map((feature, i) => (
              <div key={feature.title} className="glass-card p-8 rounded-2xl relative overflow-hidden group">
                <div className={`absolute top-0 right-0 p-32 opacity-10 bg-gradient-to-br ${feature.gradient} blur-3xl rounded-full group-hover:opacity-20 transition-opacity`} />

                <div className={`inline-flex p-3 rounded-xl bg-gradient-to-br ${feature.gradient} mb-6 shadow-lg shadow-${feature.gradient.split('-')[1]}-500/20`}>
                  <feature.icon className="w-6 h-6 text-white" />
                </div>

                <h3 className="text-xl font-bold mb-3 text-white group-hover:text-transparent group-hover:bg-clip-text group-hover:bg-gradient-to-r group-hover:from-white group-hover:to-gray-400 transition-all">
                  {feature.title}
                </h3>
                <p className="text-gray-400 group-hover:text-gray-300 transition-colors leading-relaxed">
                  {feature.desc}
                </p>
              </div>
            ))}
          </div>

          {/* Footer */}
          <footer className="text-center text-sm text-gray-500 pt-12 pb-8">
            <p className="font-medium hover:text-gray-300 transition-colors">
              Built with <span className="text-white">Next.js</span>, <span className="text-white">FastAPI</span>, and <span className="text-white">Whisper</span>
            </p>
          </footer>
        </div>
      </div>
    </main>
  );
}
