import { useState } from 'react';
import { UploadCloud, Image as ImageIcon } from 'lucide-react';

const ALLOWED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.webp', '.bmp'];

export default function ImageUploader({ onUpload, uploading, uploadProgress }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [validationError, setValidationError] = useState(null);

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];
    setValidationError(null);
    if (!file) {
      setSelectedFile(null);
      return;
    }
    const lower = file.name.toLowerCase();
    const isValid = ALLOWED_EXTENSIONS.some((ext) => lower.endsWith(ext));
    if (!isValid) {
      setValidationError(`Unsupported format. Allowed: ${ALLOWED_EXTENSIONS.join(', ')}`);
      setSelectedFile(null);
      return;
    }
    setSelectedFile(file);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!selectedFile || !onUpload) return;
    await onUpload(selectedFile);
  };

  return (
    <form onSubmit={handleSubmit} className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
      <div className="border-2 border-dashed border-slate-700 rounded-xl p-6 text-center hover:border-sky-500/60 transition-colors">
        <UploadCloud className="w-9 h-9 text-sky-400 mx-auto mb-2" />
        <p className="text-sm font-medium text-slate-200">Upload a photograph containing apples and oranges</p>
        <p className="text-xs text-slate-500 mt-1">Supported formats: JPG, PNG, WEBP, BMP</p>

        <label className="mt-4 inline-block px-4 py-2 text-xs font-medium rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer">
          Choose Image
          <input
            type="file"
            accept=".jpg,.jpeg,.png,.webp,.bmp,image/*"
            onChange={handleFileChange}
            className="hidden"
          />
        </label>

        {selectedFile && (
          <div className="mt-3 inline-flex items-center gap-2 text-xs text-sky-300 bg-sky-500/10 px-3 py-1.5 rounded-lg border border-sky-500/30">
            <ImageIcon className="w-4 h-4" />
            <span>{selectedFile.name}</span>
          </div>
        )}
      </div>

      {validationError && <p className="text-xs text-rose-400">{validationError}</p>}

      {uploading && (
        <div className="space-y-1">
          <div className="flex justify-between text-xs text-slate-400">
            <span>Uploading image...</span>
            <span>{uploadProgress}%</span>
          </div>
          <div className="w-full bg-slate-800 rounded-full h-2">
            <div className="bg-sky-500 h-2 rounded-full transition-all" style={{ width: `${uploadProgress}%` }} />
          </div>
        </div>
      )}

      <button
        type="submit"
        disabled={!selectedFile || uploading}
        className="px-4 py-2 rounded-lg text-sm font-medium bg-sky-600 hover:bg-sky-500 disabled:opacity-50 text-white transition-colors cursor-pointer"
      >
        {uploading ? 'Uploading...' : 'Upload Image'}
      </button>
    </form>
  );
}
