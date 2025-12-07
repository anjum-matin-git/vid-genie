import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { videoApi, Video } from '../api';

export default function VideosPage() {
  const [videos, setVideos] = useState<Video[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedVideo, setSelectedVideo] = useState<Video | null>(null);
  const [filter, setFilter] = useState<'all' | 'completed' | 'processing' | 'failed'>('all');
  const navigate = useNavigate();

  // Polling for video status
  useEffect(() => {
    let isMounted = true;
    let intervalId: NodeJS.Timeout;

    const fetchVideos = async () => {
      try {
        const { videos } = await videoApi.list();
        if (isMounted) {
          setVideos(videos);
          setLoading(false);
          
          // Check if any videos are processing
          const hasProcessing = videos.some(v => v.status === 'processing' || v.status === 'pending');
          
          // If processing, poll every 5 seconds
          if (hasProcessing) {
            if (!intervalId) {
              intervalId = setInterval(fetchVideos, 5000);
            }
          } else {
            if (intervalId) {
              clearInterval(intervalId);
            }
          }
        }
      } catch (error) {
        console.error('Failed to fetch videos:', error);
        if (isMounted) setLoading(false);
      }
    };

    fetchVideos();

    return () => {
      isMounted = false;
      if (intervalId) clearInterval(intervalId);
    };
  }, []);

  // Scroll reveal
  useEffect(() => {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) entry.target.classList.add('active');
      });
    }, { threshold: 0.1 });
    
    document.querySelectorAll('.reveal').forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, [videos]);

  const formatDate = (d: string) => new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  const filteredVideos = filter === 'all' ? videos : videos.filter(v => v.status === filter);

  return (
    <div className="min-h-screen relative overflow-hidden bg-[#0a0a0a] selection:bg-[#10b981] selection:text-black">
      
      {/* Background Ambience */}
      <div className="fixed inset-0 z-0 pointer-events-none">
        <div className="sphere-container" style={{ top: '-20%', right: '-10%' }}>
          <div className="sphere sphere-lg" />
        </div>
        <div className="sphere-container" style={{ bottom: '10%', left: '-10%' }}>
          <div className="sphere sphere-md" style={{ animationDelay: '-5s' }} />
        </div>
        <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-20 brightness-100 contrast-150 mix-blend-overlay"></div>
      </div>

      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 px-6 py-6 transition-all duration-300">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <Link to="/" className="glass-panel px-4 py-2 rounded-full flex items-center gap-3 hover:scale-105 transition-transform">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-[#10b981] to-emerald-700 flex items-center justify-center shadow-lg shadow-[#10b981]/30">
              <svg className="w-4 h-4 text-white" viewBox="0 0 24 24" fill="currentColor">
                <path d="M8 5v14l11-7z" />
              </svg>
            </div>
            <span className="font-bold text-sm tracking-wide text-white">Viral Studio</span>
          </Link>
          
          <div className="flex items-center gap-4">
            <button 
              onClick={() => navigate('/')}
              className="hidden md:flex items-center gap-2 btn-primary py-2 px-5 text-sm"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M12 4v16m8-8H4" /></svg>
              Create New
            </button>
            <button 
              onClick={() => { localStorage.clear(); navigate('/login'); }}
              className="btn-secondary text-xs px-5 py-2.5 rounded-full"
            >
              Sign Out
            </button>
          </div>
        </div>
      </nav>

      {/* Content */}
      <main className="relative z-10 px-6 py-32">
        <div className="max-w-7xl mx-auto">
          
          {/* Header */}
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-8 mb-16 animate-fade-in-up">
            <div>
              <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-white mb-3">
                Media <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#10b981] to-emerald-400">Library</span>
              </h1>
              <p className="text-gray-400 text-lg">Manage and download your AI-generated content.</p>
            </div>
            
            {/* Filter Tabs */}
            <div className="glass-panel p-1.5 rounded-xl inline-flex">
              {['all', 'completed', 'processing', 'failed'].map((f) => (
                <button
                  key={f}
                  onClick={() => setFilter(f as any)}
                  className={`px-5 py-2.5 rounded-lg text-sm font-bold capitalize transition-all ${
                    filter === f 
                      ? 'bg-[#10b981] text-black shadow-lg shadow-[#10b981]/20' 
                      : 'text-gray-400 hover:text-white hover:bg-white/5'
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>
          </div>

          {/* Loading */}
          {loading && (
            <div className="flex justify-center py-32">
              <div className="relative w-20 h-20">
                <div className="absolute inset-0 rounded-full border-4 border-[#10b981]/20"></div>
                <div className="absolute inset-0 rounded-full border-4 border-[#10b981] border-t-transparent animate-spin"></div>
              </div>
            </div>
          )}

          {/* Empty State */}
          {!loading && videos.length === 0 && (
            <div className="glass-panel rounded-3xl p-16 flex flex-col items-center justify-center text-center animate-fade-in-up border-dashed border-white/10 bg-white/[0.02]">
              <div className="w-24 h-24 bg-[#10b981]/10 rounded-full flex items-center justify-center mb-6 animate-pulse border border-[#10b981]/20">
                <svg className="w-10 h-10 text-[#10b981]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15.75 10.5l4.72-4.72a.75.75 0 011.28.53v11.38a.75.75 0 01-1.28.53l-4.72-4.72M4.5 18.75h9a2.25 2.25 0 002.25-2.25v-9a2.25 2.25 0 00-2.25-2.25h-9A2.25 2.25 0 002.25 7.5v9a2.25 2.25 0 002.25 2.25z" />
                </svg>
              </div>
              <h3 className="text-2xl font-bold text-white mb-2">No videos yet</h3>
              <p className="text-gray-400 mb-8 max-w-md">Your library is empty. Start generating viral shorts with AI today.</p>
              <button 
                onClick={() => navigate('/')} 
                className="btn-primary"
              >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                Create First Video
              </button>
            </div>
          )}

          {/* Video Grid */}
          {!loading && filteredVideos.length > 0 && (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
              {filteredVideos.map((video, i) => (
                <div
                  key={video.id}
                  onClick={() => setSelectedVideo(video)}
                  className="group relative bg-[#141414] border border-white/10 rounded-3xl overflow-hidden cursor-pointer hover:border-[#10b981]/50 hover:shadow-[0_20px_40px_rgba(0,0,0,0.4)] transition-all duration-500 hover:-translate-y-2 reveal"
                  style={{ transitionDelay: `${i * 0.05}s` }}
                >
                  {/* Thumbnail */}
                  <div className="aspect-[9/16] bg-gradient-to-b from-gray-900 to-black relative overflow-hidden">
                    {video.status === 'processing' || video.status === 'pending' ? (
                      <div className="absolute inset-0 flex flex-col items-center justify-center bg-[#1A1A1A]">
                        <div className="w-16 h-16 relative mb-4">
                          <div className="absolute inset-0 bg-[#10b981]/20 rounded-full animate-ping"></div>
                          <div className="relative w-16 h-16 border-4 border-[#10b981] border-t-transparent rounded-full animate-spin"></div>
                        </div>
                        <span className="text-[#10b981] font-bold animate-pulse tracking-wider text-sm">CREATING MAGIC...</span>
                      </div>
                    ) : video.thumbnail_url ? (
                      <img 
                        src={video.thumbnail_url} 
                        alt="Thumbnail" 
                        className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" 
                      />
                    ) : (
                      <div className="absolute inset-0 flex items-center justify-center bg-[#1A1A1A]">
                        <svg className="w-12 h-12 text-white/10" viewBox="0 0 24 24" fill="currentColor">
                          <path d="M8 5v14l11-7z" />
                        </svg>
                      </div>
                    )}
                    
                    {/* Overlay Gradient */}
                    <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/20 to-transparent opacity-60 group-hover:opacity-40 transition-opacity duration-500" />

                    {/* Play Button */}
                    {video.status === 'completed' && (
                      <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-all duration-500 transform group-hover:scale-100 scale-75">
                        <div className="w-16 h-16 bg-[#10b981] rounded-full flex items-center justify-center shadow-xl shadow-black/50 backdrop-blur-md">
                          <svg className="w-8 h-8 text-black ml-1" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M8 5v14l11-7z" />
                          </svg>
                        </div>
                      </div>
                    )}

                    {/* Status Badge */}
                    <div className="absolute top-4 right-4">
                      <span className={`px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider backdrop-blur-xl border border-white/10 shadow-lg ${
                        video.status === 'completed' ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/20' :
                        video.status === 'processing' || video.status === 'pending' ? 'bg-yellow-500/20 text-yellow-400 border-yellow-500/20 animate-pulse' : 'bg-red-500/20 text-red-400 border-red-500/20'
                      }`}>
                        {video.status}
                      </span>
                    </div>

                    {/* Duration Badge */}
                    <div className="absolute top-4 left-4 px-3 py-1 bg-black/60 backdrop-blur-xl rounded-full border border-white/10">
                      <span className="text-[10px] font-bold text-white">{video.duration}s</span>
                    </div>
                  </div>

                  {/* Content */}
                  <div className="p-6">
                    <h3 className="text-white font-bold text-lg line-clamp-2 mb-3 group-hover:text-[#10b981] transition-colors leading-tight">
                      {video.prompt}
                    </h3>
                    <div className="flex items-center justify-between text-xs font-medium text-gray-500">
                      <span>{formatDate(video.created_at)}</span>
                      <span>Video</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* Immersive Video Modal */}
      {selectedVideo && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center p-4 md:p-8 bg-black/95 backdrop-blur-xl animate-fade-in"
          onClick={() => setSelectedVideo(null)}
        >
          <div 
            className="relative w-full max-w-7xl h-full max-h-[90vh] flex flex-col md:flex-row bg-[#0F0F0F] border border-white/10 rounded-3xl overflow-hidden shadow-2xl animate-fade-in-up"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Close Button */}
            <button
              onClick={() => setSelectedVideo(null)}
              className="absolute top-6 right-6 z-20 p-2 bg-black/50 hover:bg-white/10 rounded-full text-white/70 hover:text-white transition-all backdrop-blur-md border border-white/10"
            >
              <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>

            {/* Video Player Section */}
            <div className="flex-1 bg-black flex items-center justify-center relative group p-8 md:p-12">
              {selectedVideo.video_url ? (
                <video 
                  src={selectedVideo.video_url} 
                  controls 
                  autoPlay 
                  className="max-h-full w-auto rounded-xl shadow-2xl ring-1 ring-white/10"
                />
              ) : (
                <div className="text-center p-8">
                  <div className="w-20 h-20 bg-white/5 rounded-full flex items-center justify-center mx-auto mb-6">
                    {selectedVideo.status === 'processing' || selectedVideo.status === 'pending' ? (
                         <div className="relative w-full h-full">
                            <div className="absolute inset-0 bg-[#10b981]/20 rounded-full animate-ping"></div>
                            <div className="relative w-full h-full border-4 border-[#10b981] border-t-transparent rounded-full animate-spin"></div>
                         </div>
                    ) : (
                        <svg className="w-10 h-10 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" />
                        </svg>
                    )}
                  </div>
                  <h3 className="text-xl font-bold text-white mb-2">
                    {selectedVideo.status === 'processing' || selectedVideo.status === 'pending' ? 'Generating Video...' : 'Video Unavailable'}
                  </h3>
                  <p className="text-gray-400">
                    {selectedVideo.status === 'processing' || selectedVideo.status === 'pending' 
                        ? 'AI is crafting your viral masterpiece. This usually takes 1-2 minutes.' 
                        : 'There was an issue loading this video.'}
                  </p>
                </div>
              )}
            </div>

            {/* Sidebar Info */}
            <div className="w-full md:w-[400px] bg-[#121212] border-l border-white/5 p-8 flex flex-col overflow-y-auto">
              <div className="mb-auto">
                <div className="mb-8">
                  <h2 className="text-2xl font-bold text-white mb-2 leading-tight">{selectedVideo.prompt}</h2>
                  <div className="flex items-center gap-2 text-sm text-gray-400">
                     <span>Created on {formatDate(selectedVideo.created_at)}</span>
                  </div>
                </div>
                
                <div className="space-y-4">
                  <div className="p-4 bg-white/5 rounded-xl border border-white/5">
                    <span className="text-xs text-gray-500 uppercase tracking-wider font-bold block mb-2">Status</span>
                    <span className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${
                      selectedVideo.status === 'completed' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-yellow-500/20 text-yellow-400'
                    }`}>
                      <span className={`w-2 h-2 rounded-full ${selectedVideo.status === 'completed' ? 'bg-emerald-400' : 'bg-yellow-400 animate-pulse'}`}></span>
                      {selectedVideo.status}
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div className="p-4 bg-white/5 rounded-xl border border-white/5">
                      <span className="text-xs text-gray-500 uppercase tracking-wider font-bold block mb-1">Duration</span>
                      <span className="text-lg font-bold text-white">{selectedVideo.duration}s</span>
                    </div>
                    <div className="p-4 bg-white/5 rounded-xl border border-white/5">
                      <span className="text-xs text-gray-500 uppercase tracking-wider font-bold block mb-1">Format</span>
                      <span className="text-lg font-bold text-white">9:16</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="space-y-3 mt-8 pt-8 border-t border-white/5">
                {selectedVideo.video_url && (
                  <a
                    href={selectedVideo.video_url}
                    download
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center justify-center gap-2 w-full py-4 bg-[#10b981] hover:bg-emerald-500 text-black font-bold rounded-xl transition-all shadow-lg shadow-[#10b981]/20 hover:shadow-[#10b981]/40 hover:-translate-y-1"
                  >
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                    </svg>
                    Download Video
                  </a>
                )}
                
                <button 
                  onClick={() => setSelectedVideo(null)}
                  className="w-full py-4 bg-white/5 hover:bg-white/10 text-white font-bold rounded-xl transition-all border border-white/5 hover:border-white/20"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
