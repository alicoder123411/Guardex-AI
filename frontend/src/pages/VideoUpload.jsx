import { useState } from 'react';
import VideoUploader from '../components/video/VideoUploader';
import VideoPlayer from '../components/video/VideoPlayer';
import ProcessingProgress from '../components/video/ProcessingProgress';
import VideoResults from '../components/video/VideoResults';
import { useVideoUpload } from '../hooks/useVideoUpload';

export default function VideoUpload() {
  const {
    uploading,
    uploadProgress,
    processingStatus,
    processingProgress,
    processingMessage,
    videoRecord,
    results,
    error,
    handleUpload,
    startProcessing,
  } = useVideoUpload();

  const [pixelsPerMeter, setPixelsPerMeter] = useState('100');
  const [beltRoiText, setBeltRoiText] = useState('');

  const handleStart = () => {
    if (!videoRecord?.id) return;
    const options = { opticalFlowMethod: 'raft' };
    const ppm = Number(pixelsPerMeter);
    if (ppm > 0) {
      options.pixelsPerMeter = ppm;
    }
    if (beltRoiText.trim()) {
      const points = beltRoiText
        .split(';')
        .map((pair) => pair.trim().split(',').map((n) => Number(n.trim())))
        .filter((pair) => pair.length === 2 && !Number.isNaN(pair[0]) && !Number.isNaN(pair[1]));
      if (points.length >= 3) {
        options.beltRoiPolygon = points;
      }
    }
    startProcessing(videoRecord.id, options);
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-100">Video Upload & Analysis</h2>
        <p className="text-sm text-slate-400">Upload recorded conveyor belt footage for object counting and speed estimation.</p>
      </div>

      {error && (
        <div className="bg-rose-500/10 border border-rose-500/30 rounded-xl p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      <VideoUploader onUpload={handleUpload} uploading={uploading} uploadProgress={uploadProgress} />

      {videoRecord?.id && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="text-xs text-slate-300">
              Uploaded: <span className="font-mono text-sky-400">{videoRecord.filename}</span>
            </div>
            <button
              type="button"
              disabled={processingStatus === 'processing'}
              onClick={handleStart}
              className="px-4 py-2 rounded-lg text-xs font-medium bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white cursor-pointer"
            >
              {processingStatus === 'processing' ? 'Processing...' : 'Start Processing'}
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-3 border-t border-slate-800 text-xs">
            <div>
              <label className="block text-slate-400 mb-1">Calibration (pixels / meter)</label>
              <input
                type="number"
                min="1"
                value={pixelsPerMeter}
                onChange={(e) => setPixelsPerMeter(e.target.value)}
                className="w-full px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-slate-100"
              />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Belt ROI Polygon (optional: x1,y1; x2,y2; x3,y3; x4,y4)</label>
              <input
                type="text"
                value={beltRoiText}
                onChange={(e) => setBeltRoiText(e.target.value)}
                placeholder="e.g. 140,340; 860,220; 860,265; 140,425"
                className="w-full px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-slate-100 placeholder-slate-600"
              />
            </div>
          </div>
          <p className="text-[11px] text-slate-500">
            Belt Speed Estimator: Pretrained RAFT Small (torchvision optical flow)
          </p>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ProcessingProgress
          status={processingStatus}
          progress={processingProgress}
          message={processingMessage}
        />
        <VideoResults results={results} />
      </div>

      <VideoPlayer src={results?.processedVideoUrl || null} title="Processed Video Preview" />
    </div>
  );
}
