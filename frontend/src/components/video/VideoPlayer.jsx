import { useState } from 'react';

export default function VideoPlayer({ src, title = 'Video Preview' }) {
  const [loadError, setLoadError] = useState(false);

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
      <h3 className="text-sm font-semibold text-slate-200 mb-3">{title}</h3>
      {src ? (
        <div className="space-y-2">
          <video
            key={src}
            src={src}
            controls
            preload="metadata"
            onLoadedData={() => setLoadError(false)}
            onError={() => setLoadError(true)}
            className="w-full rounded-lg bg-black max-h-96"
          />
          {loadError && (
            <p className="text-xs text-rose-400">
              Unable to load video from {src}. Ensure the backend server was restarted to serve /uploads.
            </p>
          )}
        </div>
      ) : (
        <div className="h-56 rounded-lg bg-slate-950 border border-slate-800 flex items-center justify-center text-xs text-slate-500">
          No video loaded for preview.
        </div>
      )}
    </div>
  );
}
