export default function DetectionOverlay({ detections = [] }) {
  if (!detections.length) return null;

  return (
    <div className="pointer-events-none absolute inset-0">
      {detections.map((item) => (
        <div
          key={item.trackId}
          className="absolute border-2 border-sky-400 rounded text-[10px] text-sky-200 bg-sky-950/60 px-1"
          style={{
            left: `${item.x ?? 0}%`,
            top: `${item.y ?? 0}%`,
            width: `${item.width ?? 10}%`,
            height: `${item.height ?? 10}%`,
          }}
        >
          ID #{item.trackId}
        </div>
      ))}
    </div>
  );
}
