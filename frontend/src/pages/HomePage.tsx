import { useState, useEffect, useRef } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { videoApi } from '../api';

// Sample video previews (using placeholder images similar to the template)
const samplePreviews = [
  'https://images.unsplash.com/photo-1557804506-669a67965ba0?w=400&h=400&fit=crop',
  'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=400&h=400&fit=crop',
  'https://images.unsplash.com/photo-1633356122544-f134324a6cee?w=400&h=400&fit=crop',
  'https://images.unsplash.com/photo-1614850523459-c2f4c699c52e?w=400&h=400&fit=crop',
];

type Stage = 'idle' | 'researching' | 'writing' | 'voiceover' | 'generating' | 'assembling' | 'complete' | 'error';

export default function HomePage() {
  const [prompt, setPrompt] = useState('');
  const [videoType, setVideoType] = useState('explainer');
  const [duration, setDuration] = useState<10 | 20 | 30>(30);
  const [isGenerating, setIsGenerating] = useState(false);
  const [stage, setStage] = useState<Stage>('idle');
  const [progress, setProgress] = useState(0);
  const [progressMessage, setProgressMessage] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const navigate = useNavigate();

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 150)}px`;
    }
  }, [prompt]);

  // Poll for progress
  useEffect(() => {
    if (!isGenerating) return;
    let pollInterval: NodeJS.Timeout;
    
    const pollProgress = async () => {
      try {
        const { videos } = await videoApi.list();
        const recent = videos[0];
        
        if (recent?.status === 'processing' && recent.progress_message) {
          let cleanMsg = recent.progress_message;
          if (cleanMsg.includes('Researching')) cleanMsg = "Analyzing viral trends...";
          else if (cleanMsg.includes('script')) cleanMsg = "Writing script...";
          else if (cleanMsg.includes('voiceover')) cleanMsg = "Generating voiceover...";
          else if (cleanMsg.includes('subtitles')) cleanMsg = "Syncing subtitles...";
          else if (cleanMsg.includes('scenes')) cleanMsg = "Creating video scenes...";
          else if (cleanMsg.includes('Assembling')) cleanMsg = "Final assembly...";
          setProgressMessage(cleanMsg);
          
          const msg = recent.progress_message.toLowerCase();
          if (msg.includes('research')) { setStage('researching'); setProgress(15); }
          else if (msg.includes('script')) { setStage('writing'); setProgress(30); }
          else if (msg.includes('voiceover')) { setStage('voiceover'); setProgress(50); }
          else if (msg.includes('scene') || msg.includes('generat')) { setStage('generating'); setProgress(75); }
          else if (msg.includes('assembl')) { setStage('assembling'); setProgress(90); }
        } else if (recent?.status === 'completed') {
          setProgress(100);
          setStage('complete');
          clearInterval(pollInterval);
          setTimeout(() => navigate('/videos'), 1500);
        } else if (recent?.status === 'failed') {
          setStage('error');
          setIsGenerating(false);
          clearInterval(pollInterval);
        }
      } catch (e) { console.error("Polling error", e); }
    };
    
    pollProgress();
    pollInterval = setInterval(pollProgress, 2000);
    return () => clearInterval(pollInterval);
  }, [isGenerating, navigate]);

  const handleGenerate = async () => {
    if (!prompt.trim() || isGenerating) return;
    setIsGenerating(true);
    setStage('researching');
    setProgress(5);
    
    try {
      await videoApi.create(prompt, duration);
    } catch (error) {
      console.error('Generation failed:', error);
      setStage('error');
      setTimeout(() => {
        setIsGenerating(false);
        setStage('idle');
        setProgress(0);
      }, 3000);
    }
  };

  return (
    <div className="min-h-screen relative overflow-hidden main-gradient-bg">
      
      {/* Background Effects */}
      <div className="fixed inset-0 z-0 pointer-events-none overflow-hidden">
        {/* Main gradient orb */}
        <div className="gradient-orb orb-purple" />
        <div className="gradient-orb orb-pink" />
        
        {/* Floating stars */}
        {[...Array(12)].map((_, i) => (
          <span 
            key={i} 
            className="floating-star"
            style={{
              left: `${10 + (i * 8)}%`,
              top: `${15 + (i % 4) * 20}%`,
              animationDelay: `${i * 0.5}s`
            }}
          >
            ✦
          </span>
        ))}
        
        {/* Dots pattern */}
        <div className="absolute inset-0 dots-pattern opacity-30" />
      </div>

      {/* Navigation */}
      <nav className="relative z-50 px-6 py-5">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          {/* Logo + Nav Links */}
          <div className="nav-pill">
            <Link to="/" className="flex items-center gap-2 mr-4">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#A855F7] to-[#EC4899] flex items-center justify-center">
                <svg className="w-4 h-4 text-white" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M8 5v14l11-7z" />
                </svg>
              </div>
            </Link>
            <div className="hidden md:flex items-center gap-1">
              <Link to="/videos" className="nav-link">My Videos</Link>
              <Link to="/pricing" className="nav-link">Pricing</Link>
              <Link to="/about" className="nav-link">About</Link>
            </div>
          </div>
          
          {/* CTA Button */}
          <button 
            onClick={() => navigate('/videos')}
            className="btn-outline-gradient"
          >
            Dashboard
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative z-10 pt-16 pb-8 px-6">
        <div className="max-w-6xl mx-auto text-center">
          
          {/* Badge */}
          <div className="badge badge-line mb-8 animate-fade-in">
            UNLOCK YOUR CREATIVE POTENTIAL
          </div>

          {/* Headline */}
          <h1 className="heading-display text-white mb-6 animate-fade-in-up">
            Fastest & Easiest Way to<br />
            <span className="text-gradient">Generate Short Videos</span>
          </h1>

          <p className="text-[#9CA3AF] text-lg mb-10 max-w-2xl mx-auto animate-fade-in-up delay-1">
            Generate unlimited short videos at once with automatic captions,
            effects, and music.
          </p>

          {/* CTA Button */}
          <button 
            onClick={() => document.getElementById('generator')?.scrollIntoView({ behavior: 'smooth' })}
            className="btn-primary mb-16 animate-fade-in-up delay-2"
          >
            Start 7 Days Trial
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </button>
        </div>
      </section>

      {/* Main Generator Section */}
      <section id="generator" className="relative z-10 px-6 pb-16">
        <div className="max-w-6xl mx-auto">
          
          {isGenerating ? (
            /* Loading State */
            <div className="glass-card p-12 max-w-xl mx-auto animate-fade-in-scale">
              <div className="flex flex-col items-center">
                {/* Spinner */}
                <div className="relative w-32 h-32 mb-8">
                  <div className="absolute inset-0 rounded-full border-4 border-[#1A1831]" />
                  <svg className="absolute inset-0 w-full h-full -rotate-90" viewBox="0 0 100 100">
                    <circle 
                      cx="50" cy="50" r="46" 
                      fill="none" 
                      stroke="url(#progressGradient)" 
                      strokeWidth="8"
                      strokeLinecap="round"
                      strokeDasharray={289}
                      strokeDashoffset={289 - (289 * progress / 100)}
                      className="transition-all duration-500"
                    />
                    <defs>
                      <linearGradient id="progressGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stopColor="#A855F7" />
                        <stop offset="100%" stopColor="#EC4899" />
                      </linearGradient>
                    </defs>
                  </svg>
                  <div className="absolute inset-0 flex items-center justify-center">
                    <span className="text-3xl font-bold text-white">{Math.round(progress)}%</span>
                  </div>
                </div>
                
                <h3 className="text-xl font-semibold text-white mb-2">
                  {progressMessage || 'Initializing...'}
                </h3>
                <p className="text-[#6B7280] text-sm">Creating your masterpiece</p>
                
                {/* Progress dots */}
                <div className="flex gap-2 mt-6">
                  {['researching', 'writing', 'voiceover', 'generating', 'assembling'].map((s, i) => {
                    const stages = ['researching', 'writing', 'voiceover', 'generating', 'assembling'];
                    const currentIdx = stages.indexOf(stage);
                    return (
                      <div 
                        key={s}
                        className={`w-2 h-2 rounded-full transition-all ${
                          currentIdx >= i ? 'bg-[#A855F7]' : 'bg-[#1A1831]'
                        } ${currentIdx === i ? 'scale-125 shadow-[0_0_10px_#A855F7]' : ''}`}
                      />
                    );
                  })}
                </div>
              </div>
            </div>
          ) : (
            /* Generator UI - Matching VidGenie Layout */
            <div className="flex flex-col lg:flex-row gap-6 items-stretch">
              
              {/* Left Panel - Input */}
              <div className="glass-card p-6 lg:w-[380px] flex-shrink-0">
                <div className="flex items-center gap-2 mb-6">
                  <span className="text-lg">✨</span>
                  <h2 className="text-white font-semibold">Turn your Text into Video</h2>
                </div>

                {/* Video Type Selector */}
                <div className="mb-5">
                  <label className="text-sm text-[#9CA3AF] mb-2 block">Select video type</label>
                  <select 
                    value={videoType}
                    onChange={(e) => setVideoType(e.target.value)}
                    className="select-field"
                  >
                    <option value="explainer">I want Explainer Videos</option>
                    <option value="story">I want Story Videos</option>
                    <option value="tutorial">I want Tutorial Videos</option>
                    <option value="promo">I want Promotional Videos</option>
                  </select>
                </div>

                {/* Duration Selector */}
                <div className="mb-5">
                  <label className="text-sm text-[#9CA3AF] mb-2 block">Duration</label>
                  <div className="flex gap-2">
                    {[10, 20, 30].map((d) => (
                      <button
                        key={d}
                        onClick={() => setDuration(d as 10 | 20 | 30)}
                        className={`flex-1 py-3 rounded-lg text-sm font-semibold transition-all ${
                          duration === d
                            ? 'bg-gradient-to-r from-[#A855F7] to-[#EC4899] text-white'
                            : 'bg-[#151329] text-[#9CA3AF] hover:text-white border border-[#ffffff10]'
                        }`}
                      >
                        {d}s
                      </button>
                    ))}
                  </div>
                </div>

                {/* Prompt Input */}
                <div className="mb-6">
                  <label className="text-sm text-[#9CA3AF] mb-2 block">
                    Write your #Prompt in your language
                  </label>
                  <textarea
                    ref={textareaRef}
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Imagine a playful elephant calf skating on snow, decked out in a vibrant patchwork outfit..."
                    className="input-field min-h-[120px] resize-none"
                  />
                </div>

                {/* Generate Button */}
                <button
                  onClick={handleGenerate}
                  disabled={!prompt.trim()}
                  className="btn-generate"
                >
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
                  </svg>
                  Generate
                </button>
              </div>

              {/* Center - Video Previews */}
              <div className="flex-1 flex flex-col gap-4">
                {/* Video Grid */}
                <div className="glass-card p-4 flex-1">
                  <div className="video-grid h-full">
                    {samplePreviews.map((src, i) => (
                      <div key={i} className="video-grid-item">
                        <img src={src} alt={`Preview ${i + 1}`} />
                      </div>
                    ))}
                  </div>
                </div>
                
                {/* Audio Wave */}
                <div className="glass-card p-6">
                  <div className="audio-wave">
                    {[...Array(40)].map((_, i) => (
                      <div 
                        key={i} 
                        className="bar"
                        style={{
                          height: `${20 + Math.sin(i * 0.5) * 30 + Math.random() * 20}%`,
                          animationDelay: `${i * 0.05}s`
                        }}
                      />
                    ))}
                  </div>
                </div>
              </div>

              {/* Right - Feature Icons */}
              <div className="feature-icon-bar hidden lg:flex">
                {[
                  <svg key="1" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>,
                  <svg key="2" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}><path d="M12 1a3 3 0 00-3 3v8a3 3 0 006 0V4a3 3 0 00-3-3z"/><path d="M19 10v2a7 7 0 01-14 0v-2M12 19v4M8 23h8"/></svg>,
                  <svg key="3" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>,
                  <svg key="4" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}><path d="M14.5 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V7.5L14.5 2z"/><path d="M14 2v6h6"/></svg>,
                  <svg key="5" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>,
                  <svg key="6" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>,
                  <svg key="7" className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}><path d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z"/></svg>,
                ].map((icon, i) => (
                  <button key={i} className={`feature-icon ${i === 0 ? 'active' : ''}`}>
                    {icon}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </section>

      {/* Bottom Features Bar */}
      <section className="relative z-10 px-6 pb-20">
        <div className="flex justify-center">
          <div className="features-bar">
            <div className="features-bar-item">
              <svg className="w-5 h-5 text-[#A855F7]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}>
                <path d="M12 1a3 3 0 00-3 3v8a3 3 0 006 0V4a3 3 0 00-3-3z"/>
                <path d="M19 10v2a7 7 0 01-14 0v-2M12 19v4M8 23h8"/>
              </svg>
              AI Voice
            </div>
            <div className="features-bar-dot" />
            <div className="features-bar-item">
              <svg className="w-5 h-5 text-[#A855F7]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}>
                <rect x="3" y="3" width="18" height="18" rx="2"/>
                <circle cx="8.5" cy="8.5" r="1.5"/>
                <path d="M21 15l-5-5L5 21"/>
              </svg>
              AI Backgrounds
            </div>
            <div className="features-bar-dot" />
            <div className="features-bar-item">
              <svg className="w-5 h-5 text-[#A855F7]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}>
                <path d="M14.5 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V7.5L14.5 2z"/>
                <path d="M14 2v6h6"/>
              </svg>
              AI Script Generator
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 py-8 px-6 border-t border-white/5">
        <div className="max-w-6xl mx-auto flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#A855F7] to-[#EC4899] flex items-center justify-center">
              <svg className="w-4 h-4 text-white" viewBox="0 0 24 24" fill="currentColor">
                <path d="M8 5v14l11-7z" />
              </svg>
            </div>
            <span className="font-semibold text-white">VidGenie</span>
          </div>
          <p className="text-[#6B7280] text-sm">© 2025 VidGenie. All rights reserved.</p>
          <button 
            onClick={() => { localStorage.clear(); navigate('/login'); }}
            className="text-[#6B7280] hover:text-white text-sm transition-colors"
          >
            Sign Out
          </button>
        </div>
      </footer>
    </div>
  );
}
