import { useState } from 'react';
import ImageUploader from '../components/ImageUploader';
import ReferenceSelector from '../components/ReferenceSelector';
import DetectionCanvas from '../components/DetectionCanvas';
import DetectionResults from '../components/DetectionResults';
import ProcessingStatus from '../components/ProcessingStatus';
import { uploadImage, processDetection } from '../services/detectionApi';

export default function DetectionPage() {
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [imageRecord, setImageRecord] = useState(null);
  const [appleRef, setAppleRef] = useState(null);
  const [orangeRef, setOrangeRef] = useState(null);
  const [similarityThreshold, setSimilarityThreshold] = useState('0.45');
  const [status, setStatus] = useState('waiting');
  const [statusMsg, setStatusMsg] = useState('');
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleUpload = async (file) => {
    setUploading(true);
    setUploadProgress(0);
    setError(null);
    setResults(null);
    setAppleRef(null);
    setOrangeRef(null);
    setStatus('processing');
    setStatusMsg('Uploading image...');
    try {
      const res = await uploadImage(file, (e) => {
        if (e.total) setUploadProgress(Math.round((e.loaded * 100) / e.total));
      });
      setImageRecord(res?.data || res);
      setStatus('waiting');
      setStatusMsg('Image uploaded. Click "Detect Apples & Oranges" directly, or optionally draw reference boxes.');
    } catch (err) {
      setStatus('error');
      setError(err.response?.data?.message || err.message || 'Image upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleDetect = async () => {
    if (!imageRecord?.id) return;
    setError(null);
    setStatus('processing');
    setStatusMsg('Running classical CV preprocessing, watershed segmentation, feature extraction, and matching...');
    try {
      const payload = {
        imageId: imageRecord.id,
        config: {
          similarityThreshold: Number(similarityThreshold) || 0.45,
        },
      };
      if (appleRef && orangeRef) {
        payload.appleRef = appleRef;
        payload.orangeRef = orangeRef;
      }
      const res = await processDetection(payload);
      setResults(res?.data || res);
      setStatus('completed');
      setStatusMsg('Classical CV detection completed.');
    } catch (err) {
      setStatus('error');
      setError(err.response?.data?.message || err.message || 'Detection failed');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-100">Classical CV Fruit Detection</h2>
        <p className="text-sm text-slate-400">
          Reference-based apple and orange detection using OpenCV, LAB/HSV/Shape/LBP/HOG features, and Watershed segmentation (no deep learning or pretrained models).
        </p>
      </div>

      {error && (
        <div className="bg-rose-500/10 border border-rose-500/30 rounded-xl p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      <ProcessingStatus status={status} message={statusMsg} />

      <ImageUploader onUpload={handleUpload} uploading={uploading} uploadProgress={uploadProgress} />

      {imageRecord?.imageUrl && (
        <>
          <ReferenceSelector
            imageUrl={imageRecord.imageUrl}
            appleRef={appleRef}
            orangeRef={orangeRef}
            onSelectApple={setAppleRef}
            onSelectOrange={setOrangeRef}
          />

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-3 text-xs">
              <label className="text-slate-400">Similarity Threshold:</label>
              <input
                type="number"
                step="0.05"
                min="0.1"
                max="0.95"
                value={similarityThreshold}
                onChange={(e) => setSimilarityThreshold(e.target.value)}
                className="w-24 px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-slate-100"
              />
            </div>
            <button
              type="button"
              disabled={status === 'processing'}
              onClick={handleDetect}
              className="px-5 py-2 rounded-lg text-sm font-medium bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white cursor-pointer"
            >
              {status === 'processing' ? 'Detecting...' : 'Detect Apples & Oranges'}
            </button>
          </div>
        </>
      )}

      <DetectionResults results={results} />
      <DetectionCanvas annotatedImageUrl={results?.annotatedImageUrl || null} />
    </div>
  );
}
