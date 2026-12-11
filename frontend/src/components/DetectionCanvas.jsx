export default function DetectionCanvas({ annotatedImageUrl }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
      <h3 className="text-sm font-semibold text-slate-200">Annotated Detection Output</h3>
      {annotatedImageUrl ? (
        <img
          src={annotatedImageUrl}
          alt="Classical CV Annotated Detections"
          className="max-w-full max-h-[520px] rounded-lg border border-slate-800"
        />
      ) : (
        <div className="h-56 rounded-lg bg-slate-950 border border-slate-800 flex items-center justify-center text-xs text-slate-500">
          Run detection to view bounding boxes, class labels, and counts.
        </div>
      )}
    </div>
  );
}
